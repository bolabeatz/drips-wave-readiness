import fnmatch
import re
from pathlib import Path
from .base import F
from project_prep import utils as U

SECRET_PATTERNS = [
    r"sk_[A-Za-z0-9]{20,}",
    r"pk_[A-Za-z0-9]{20,}",
    r"ghp_[A-Za-z0-9]{36}",
    r"gho_[A-Za-z0-9]{36}",
    r"xox[bap]-[A-Za-z0-9-]{10,}",
    r"-----BEGIN (RSA |EC |OPENSSH |)PRIVATE KEY-----",
    r"0x[0-9a-fA-F]{64}",
]

BUILD_ARTIFACTS = ["node_modules/", "build/", "dist/", "out/", ".next/", "target/", "*.wasm", "*.js.map", ".dart_tool/"]

def run(project, profile, options):
    findings = []
    root = Path(project)
    # 1.1 LICENSE
    lic = U.has_any(project, ["LICENSE","LICENSE.md","LICENSE.txt"])
    findings.append(F("HYG-001","Hygiene","LICENSE file","pass" if lic else "fail","high" if not lic else "info",
        "LICENSE present" if lic else "No LICENSE file found",
        "Add a recognized open-source license (MIT recommended).", profile=profile))
    # 1.2 CoC
    coc = (root/"CODE_OF_CONDUCT.md").exists()
    findings.append(F("HYG-002","Hygiene","Code of Conduct", "pass" if coc else "fail","medium",
        "CODE_OF_CONDUCT.md present" if coc else "Missing CODE_OF_CONDUCT.md",
        "Add Contributor Covenant (template provided).", profile=profile))
    # 1.3 Contributing
    contrib = (root/"CONTRIBUTING.md").exists()
    findings.append(F("HYG-003","Hygiene","Contributing guide","pass" if contrib else "fail","medium",
        "CONTRIBUTING.md present" if contrib else "Missing CONTRIBUTING.md",
        "Add contribution guidelines.", profile=profile))
    # 1.4 Changelog
    changelog = U.has_any(project, ["CHANGELOG.md","CHANGES.md"])
    findings.append(F("HYG-004","Hygiene","Changelog","pass" if changelog else "fail","low",
        "Changelog present" if changelog else "Missing CHANGELOG.md",
        "Add Keep a Changelog entry.", profile=profile))
    # 1.5 gitignore
    gi = root/".gitignore"
    if not gi.exists():
        findings.append(F("HYG-005","Hygiene",".gitignore","fail","high",".gitignore missing","Add comprehensive .gitignore.", profile=profile))
    else:
        text = gi.read_text(errors="ignore")
        required = [".env","node_modules","build/","target/","*.wasm"]
        missing = [p for p in required if p not in text]
        if missing:
            findings.append(F("HYG-005","Hygiene",".gitignore","fail","medium",f".gitignore missing: {', '.join(missing)}","Add missing patterns.", profile=profile))
        else:
            findings.append(F("HYG-005","Hygiene",".gitignore","pass","info",".gitignore covers required patterns", profile=profile))
    # 1.6 secrets in tracked files
    tracked = U.git_files(project)
    if not tracked:
        tracked = U.all_files(project)
    secret_hits = U.grep_files(project, SECRET_PATTERNS, tracked if tracked else None)
    if secret_hits:
        ev = "; ".join(f"{f}" for f, _ in secret_hits[:5])
        findings.append(F("HYG-006","Hygiene","No committed secrets","fail","critical",
            f"Potential secrets found in {len(secret_hits)} location(s)", "Remove secrets, rotate them, use env vars.", evidence=ev, paths=[f for f,_ in secret_hits], profile=profile))
    else:
        findings.append(F("HYG-006","Hygiene","No committed secrets","pass","info","No secret patterns found in tracked files", profile=profile))
    # 1.7 build artifacts tracked
    artifact_hits = []
    for rel in tracked:
        for pat in BUILD_ARTIFACTS:
            if pat.endswith("/"):
                if rel == pat.rstrip("/") or rel.startswith(pat) or f"/{pat}" in f"/{rel}/":
                    artifact_hits.append(rel)
            else:
                if fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(Path(rel).name, pat):
                    artifact_hits.append(rel)
    artifact_hits = sorted(set(artifact_hits))
    if artifact_hits:
        findings.append(F("HYG-007","Hygiene","No committed build artifacts","fail","medium",
            f"Build artifacts tracked: {', '.join(artifact_hits[:5])}", "git rm -r --cached and add to .gitignore.", evidence=";".join(artifact_hits[:10]), profile=profile))
    else:
        findings.append(F("HYG-007","Hygiene","No committed build artifacts","pass","info","No build artifacts tracked", profile=profile))
    # secret history scan (idea 4)
    if options.get("history"):
        hist_count, hist_commits = U.git_history_hits(project, SECRET_PATTERNS)
        if hist_count:
            ev = ", ".join(hist_commits[:5])
            findings.append(F("HYG-008","Hygiene","No secrets in git history","fail","critical",
                f"Potential secrets found in git history ({hist_count} hits)",
                "Rotate exposed secrets and rewrite history if needed.", evidence=ev, profile=profile))
        else:
            findings.append(F("HYG-008","Hygiene","No secrets in git history","pass","info","No secret patterns in recent git history", profile=profile))
    # Security policy
    sp = U.has_any(project, ["SECURITY.md",".github/SECURITY.md"])
    findings.append(F("HYG-009","Hygiene","Security policy","pass" if sp else "warn","low",
        "SECURITY.md present" if sp else "No SECURITY.md",
        "Add a security policy with reporting instructions.", profile=profile))
    return findings
