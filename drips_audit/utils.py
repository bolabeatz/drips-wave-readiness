import os, subprocess, re, json
from pathlib import Path

def run_cmd(cmd, cwd=None, timeout=30):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout, r.stderr
    except Exception as e:
        return 1, "", str(e)

def read_text(p):
    try:
        return Path(p).read_text(errors="ignore")
    except Exception:
        return ""

def exists(p):
    return Path(p).exists()

def git_files(project):
    rc, out, _ = run_cmd(["git", "ls-files"], cwd=project)
    if rc != 0:
        return []
    return [x for x in out.splitlines() if x.strip()]

def grep_files(project, patterns, files=None):
    hits = []
    if files is None:
        files = git_files(project) or [str(p.relative_to(project)) for p in Path(project).rglob("*") if p.is_file()]
    for rel in files:
        p = Path(project)/rel
        if not p.is_file():
            continue
        try:
            text = p.read_text(errors="ignore")
        except Exception:
            continue
        for pat in patterns:
            for m in re.finditer(pat, text, re.IGNORECASE | re.MULTILINE):
                hits.append((rel, m.group(0)))
    return hits

def has_any(project, names):
    root = Path(project)
    return any((root/n).exists() for n in names)

def read_readme(project):
    for name in ("README.md","README.rst","README.txt","README"):
        p = Path(project)/name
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

def git_log_patch(project, max_commits=200):
    rc, out, _ = run_cmd(["git", "log", f"-{max_commits}", "-p", "--all"], cwd=project, timeout=120)
    return out if rc == 0 else ""
