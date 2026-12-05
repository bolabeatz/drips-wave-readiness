from pathlib import Path
from .base import F
from drips_audit import utils as U

def run(project, profile, options):
    findings=[]
    root=Path(project)
    wf_dir=root/".github"/"workflows"
    ymls=list(wf_dir.glob("*.yml"))+list(wf_dir.glob("*.yaml")) if wf_dir.exists() else []
    if not ymls:
        findings.append(F("CI-001","CI/CD","GitHub Actions workflow","fail","high","No workflow files","Add .github/workflows/ci.yml.", profile=profile))
        return findings
    findings.append(F("CI-001","CI/CD","GitHub Actions workflow","pass","info",f"{len(ymls)} workflow(s) found", profile=profile))
    text="\n".join(p.read_text(errors="ignore") for p in ymls)
    if "pull_request" in text:
        findings.append(F("CI-002","CI/CD","Tests run on PR","pass","info","Workflow triggers on pull_request", profile=profile))
    else:
        findings.append(F("CI-002","CI/CD","Tests run on PR","fail","high","No pull_request trigger","Add PR trigger running tests.", profile=profile))
    if "npm test" in text or "cargo test" in text or "pytest" in text or "go test" in text or "flutter test" in text:
        findings.append(F("CI-003","CI/CD","Test step present","pass","info","Test command found in workflow", profile=profile))
    else:
        findings.append(F("CI-003","CI/CD","Test step present","warn","medium","No obvious test command","Add a test step.", profile=profile))
    if "npm run build" in text or "cargo build" in text or "npm run build" in text:
        findings.append(F("CI-004","CI/CD","Build verification","pass","info","Build step found", profile=profile))
    else:
        findings.append(F("CI-004","CI/CD","Build verification","warn","low","No build step found","Add a build step.", profile=profile))
    # Supply chain: pinned actions (idea 5)
    import re
    unpinned=[m.group(0) for m in re.finditer(r"uses:\s*[^@\s]+@(master|main|latest)\b", text)]
    if unpinned:
        findings.append(F("CI-005","CI/CD","Pinned GitHub Actions","warn","medium",f"Unpinned actions: {', '.join(set(unpinned))}","Pin actions to tags or SHAs.", profile=profile))
    else:
        findings.append(F("CI-005","CI/CD","Pinned GitHub Actions","pass","info","No branch-pinned actions found", profile=profile))
    # Lint
    if "lint" in text.lower():
        findings.append(F("CI-006","CI/CD","Linting in CI","pass","info","Lint step found", profile=profile))
    else:
        findings.append(F("CI-006","CI/CD","Linting in CI","warn","low","No lint step","Add linting.", profile=profile))
    return findings
