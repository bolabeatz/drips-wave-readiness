from pathlib import Path
from .base import F
from drips_audit import utils as U

def run(project, profile, options):
    findings=[]
    root=Path(project)
    lockfiles = ["package-lock.json","pnpm-lock.yaml","yarn.lock","Cargo.lock","poetry.lock","Pipfile.lock","go.sum"]
    found_locks = [f for f in lockfiles if (root/f).exists()]
    if found_locks:
        findings.append(F("SC-001","Supply chain","Lockfile present","pass","info",f"Lockfile(s): {', '.join(found_locks)}",profile=profile))
    else:
        # Cargo.lock may be gitignored for libs; warn
        findings.append(F("SC-001","Supply chain","Lockfile present","warn","low","No lockfile found","Commit an appropriate lockfile.",profile=profile))
    # dependency audit command availability
    manifests = ["package.json","Cargo.toml","requirements.txt","pyproject.toml","go.mod"]
    if any((root/m).exists() for m in manifests):
        findings.append(F("SC-002","Supply chain","Dependency manifest present","pass","info","Manifest found",profile=profile))
    else:
        findings.append(F("SC-002","Supply chain","Dependency manifest present","warn","low","No dependency manifest","Add manifest.",profile=profile))
    # GitHub Actions pinned to SHA? (warn if only tags)
    wf_dir=root/".github"/"workflows"
    if wf_dir.exists():
        text="\n".join(p.read_text(errors="ignore") for p in wf_dir.glob("*.yml"))
        import re
        sha_pinned = len(re.findall(r"uses:\s*[^@\s]+@[0-9a-f]{40}", text))
        tag_pinned = len(re.findall(r"uses:\s*[^@\s]+@v\d", text))
        if sha_pinned > 0:
            findings.append(F("SC-003","Supply chain","SHA-pinned actions","pass","info",f"{sha_pinned} SHA-pinned action(s)",profile=profile))
        elif tag_pinned > 0:
            findings.append(F("SC-003","Supply chain","SHA-pinned actions","warn","low",f"{tag_pinned} tag-pinned action(s)","Prefer SHA pinning for security.",profile=profile))
        else:
            findings.append(F("SC-003","Supply chain","SHA-pinned actions","skip","info","No actions found","",profile=profile))
    # semgrep config
    semgrep = U.has_any(project, [".semgrep.yml",".semgrep.yaml","semgrep.yml"]) 
    findings.append(F("SC-004","Supply chain","Semgrep/security scanning config","pass" if semgrep else "warn","low",
        "Semgrep config present" if semgrep else "No Semgrep config","Add security scanning.",profile=profile))
    return findings
