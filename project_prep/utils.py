import fnmatch
import json
import os
import re
import signal
import subprocess
from pathlib import Path

MAX_FILE_BYTES = 1_000_000
SECRET_PATTERNS = [
    r"sk_[A-Za-z0-9]{20,}",
    r"pk_[A-Za-z0-9]{20,}",
    r"ghp_[A-Za-z0-9]{36}",
    r"gho_[A-Za-z0-9]{36}",
    r"xox[bap]-[A-Za-z0-9-]{10,}",
    r"-----BEGIN (RSA |EC |OPENSSH |)PRIVATE KEY-----",
    r"0x[0-9a-fA-F]{64}",
]


def run_cmd(cmd, cwd=None, timeout=30):
    try:
        proc = subprocess.Popen(
            cmd,
            cwd=cwd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            start_new_session=True,
        )
        try:
            stdout, stderr = proc.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
            return 1, "", f"command timed out after {timeout}s"
        return proc.returncode, stdout, stderr
    except Exception as e:
        return 1, "", str(e)


def read_text(p):
    try:
        path = Path(p)
        if path.stat().st_size > MAX_FILE_BYTES:
            return ""
        return path.read_text(errors="ignore")
    except Exception:
        return ""


def exists(p):
    return Path(p).exists()


def _safe_path(project, rel):
    root = Path(project).resolve()
    candidate = (root / rel).resolve()
    try:
        candidate.relative_to(root)
    except ValueError:
        return None
    if not candidate.is_file() or candidate.stat().st_size > MAX_FILE_BYTES:
        return None
    return candidate


def git_files(project):
    rc, out, _ = run_cmd(["git", "ls-files"], cwd=project)
    if rc != 0:
        return []
    return [x for x in out.splitlines() if x.strip()]

def all_files(project):
    root = Path(project).resolve()
    ignored_dirs = {".git", "node_modules", "target", "vendor", ".venv", "dist", "build", "__pycache__"}
    result = []
    for p in root.rglob("*"):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if any(part in ignored_dirs for part in rel.parts):
            continue
        try:
            if p.stat().st_size > MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        result.append(rel.as_posix())
    return result


def grep_files(project, patterns, files=None):
    hits = []
    root = Path(project).resolve()
    if files is None:
        files = git_files(project)
        if not files:
            return hits
    for rel in files:
        path = _safe_path(project, rel)
        if path is None:
            continue
        try:
            text = path.read_text(errors="ignore")
        except Exception:
            continue
        for pat in patterns:
            for m in re.finditer(pat, text, re.IGNORECASE | re.MULTILINE):
                hits.append((rel, m.group(0)))
    return hits


def has_any(project, names):
    root = Path(project)
    return any((root / n).exists() for n in names)


def read_readme(project):
    for name in ("README.md", "README.rst", "README.txt", "README"):
        p = Path(project) / name
        if p.exists():
            return p, p.read_text(errors="ignore")
    return None, ""


def gh_json(args, cwd=None):
    rc, out, err = run_cmd(["gh"] + args, cwd=cwd)
    if rc != 0:
        return None
    try:
        return json.loads(out)
    except Exception:
        return None


def redact(text):
    for pat in SECRET_PATTERNS:
        text = re.sub(pat, "[REDACTED]", text, flags=re.IGNORECASE)
    return text


def git_history_hits(project, patterns, max_commits=200):
    compiled = [re.compile(p, re.IGNORECASE) for p in patterns]
    count = 0
    commits = set()
    try:
        proc = subprocess.Popen(
            ["git", "log", f"-{max_commits}", "-p", "--all"],
            cwd=project,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            text=True,
            start_new_session=True,
        )
    except Exception:
        return 0, []
    try:
        current = None
        for line in proc.stdout:
            if line.startswith("commit "):
                parts = line.split()
                current = parts[1] if len(parts) > 1 else None
                continue
            for pat in compiled:
                if pat.search(line):
                    count += 1
                    if current:
                        commits.add(current)
                    break
    finally:
        try:
            proc.kill()
        except ProcessLookupError:
            pass
        proc.wait()
    return count, sorted(commits)


def _parse_simple_yaml(text):
    result = {"ignore": [], "ignore_paths": {}}
    current = None
    current_id = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        s = line.strip()
        if s == "ignore:":
            current = "ignore"
            current_id = None
            continue
        if s == "ignore_paths:":
            current = "ignore_paths"
            current_id = None
            continue
        if current == "ignore":
            if s.startswith("- "):
                result["ignore"].append(s[2:].strip().strip("\"'"))
            elif ":" in s and s.split(":", 1)[0].strip() == "ignore":
                val = s.split(":", 1)[1].strip()
                if val.startswith("[") and val.endswith("]"):
                    result["ignore"].extend(x.strip().strip("\"'") for x in val[1:-1].split(",") if x.strip())
            continue
        if current == "ignore_paths":
            if indent <= 2 and s.endswith(":") and not s.startswith("-"):
                key = s[:-1].strip().strip("\"'")
                current_id = key
                result["ignore_paths"].setdefault(key, [])
            elif s.startswith("- ") and current_id is not None:
                result["ignore_paths"][current_id].append(s[2:].strip().strip("\"'"))
            elif ":" in s and not s.startswith("-"):
                key, val = s.split(":", 1)
                key = key.strip().strip("\"'")
                val = val.strip()
                if val.startswith("[") and val.endswith("]"):
                    result["ignore_paths"][key] = [x.strip().strip("\"'") for x in val[1:-1].split(",") if x.strip()]
                    current_id = key
                else:
                    current_id = key
                    result["ignore_paths"].setdefault(key, [])
            continue
    return result


def load_config(project):
    root = Path(project)
    for name in (".project-prep.json", ".project-prep.yaml", ".project-prep.yml"):
        p = root / name
        if not p.exists():
            continue
        text = p.read_text(errors="ignore")
        if name.endswith(".json"):
            try:
                import json
                return json.loads(text)
            except Exception:
                return {}
        return _parse_simple_yaml(text)
    return {}


def collect_ignored_ids(project, options=None, config_path=None):
    options = options or {}
    ignored = set()
    for value in options.get("ignore", []) or []:
        for item in str(value).split(","):
            item = item.strip()
            if item:
                ignored.add(item.upper())
    if config_path:
        try:
            config = json.loads(Path(config_path).read_text(errors='ignore')) if str(config_path).endswith('.json') else load_config(project)
        except Exception:
            config = load_config(project)
    else:
        config = load_config(project)
    for item in config.get("ignore", []) or []:
        if isinstance(item, str) and item.strip():
            ignored.add(item.strip().upper())
    # Inline suppression markers, e.g. # project-prep: ignore SEC-009
    files = git_files(project) or all_files(project)
    for rel in files:
        path = _safe_path(project, rel)
        if path is None:
            continue
        try:
            text = path.read_text(errors="ignore")
        except Exception:
            continue
        for match in re.finditer(r"project[-_ ]?prep\s*[:\-]?\s*ignore\s+([A-Za-z0-9-]+)", text, re.IGNORECASE):
            ignored.add(match.group(1).upper())
    return ignored, config


def apply_suppressions(findings, project, options=None, config_path=None):
    options = options or {}
    ignored, config = collect_ignored_ids(project, options, config_path=config_path)
    path_rules = config.get("ignore_paths", {}) if isinstance(config, dict) else {}
    for finding in findings:
        if finding.id.upper() in ignored:
            finding.status = "skip"
            finding.message = f"{finding.message} (ignored by configuration)"
            continue
        patterns = path_rules.get(finding.id, []) if isinstance(path_rules, dict) else []
        if patterns:
            matched = False
            for pattern in patterns:
                if getattr(finding, "paths", None):
                    for path in finding.paths:
                        if fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch(Path(path).name, pattern):
                            matched = True
                            break
                if not matched and (fnmatch.fnmatch(finding.evidence or "", pattern) or pattern in (finding.evidence or "")):
                    matched = True
                if matched:
                    break
            if matched:
                finding.status = "skip"
                finding.message = f"{finding.message} (ignored by path rule)"
    return findings
