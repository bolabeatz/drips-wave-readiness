from pathlib import Path
import re
import subprocess
from .base import F
from drips_audit import utils as U

def run(project, profile, options):
    findings=[]
    root=Path(project)
    readme_path, readme = U.read_readme(project)
    if not readme_path:
        findings.append(F("DOC-001","Documentation","README.md","fail","high","README missing","Add a comprehensive README.", profile=profile))
    else:
        lines = len(readme.splitlines())
        status = "pass" if lines >= 20 else "warn"
        findings.append(F("DOC-001","Documentation","README.md", status, "medium" if status=="warn" else "info",
            f"README present ({lines} lines)", "Expand README with setup, usage, testing.", profile=profile))
        required_sections = ["install","usage","test","deploy"]
        lower = readme.lower()
        missing = [s for s in required_sections if s not in lower]
        if missing:
            findings.append(F("DOC-002","Documentation","README sections","warn","low",
                f"README may be missing sections: {', '.join(missing)}","Add installation, usage, testing, deployment sections.", profile=profile))
        else:
            findings.append(F("DOC-002","Documentation","README sections","pass","info","README has common sections", profile=profile))
    # Architecture docs
    arch = U.has_any(project, ["ARCHITECTURE.md","DESIGN.md","docs/architecture.md","docs/ARCHITECTURE.md"])
    findings.append(F("DOC-003","Documentation","Architecture documentation","pass" if arch else "warn","low",
        "Architecture doc present" if arch else "No architecture documentation",
        "Add ARCHITECTURE.md covering components and data flow.", profile=profile))
    # Env docs
    env_example = (root/".env.example").exists() or (root/".env.sample").exists()
    readme_has_env = "environment" in (readme.lower() if readme else "")
    if env_example or readme_has_env:
        findings.append(F("DOC-004","Documentation","Environment variables documented","pass","info","Environment variables documented", profile=profile))
    else:
        findings.append(F("DOC-004","Documentation","Environment variables documented","fail","medium","No .env.example or env docs","Create .env.example and document variables.", profile=profile))
    # API docs
    api_docs = U.has_any(project, ["API.md","docs/api.md","openapi.yaml","openapi.json","swagger.yaml"])
    if api_docs:
        findings.append(F("DOC-005","Documentation","API documentation","pass","info","API documentation present", profile=profile))
    else:
        findings.append(F("DOC-005","Documentation","API documentation","warn","low","No API documentation found","Document endpoints if the project has an API.", profile=profile))
    # Deployment evidence (idea 3)
    deploy_patterns = [r"contract\s*id", r"deployer", r"transaction\s*hash", r"ledger", r"testnet|mainnet"]
    deploy_hits = 0
    for pat in deploy_patterns:
        if re.search(pat, readme or "", re.IGNORECASE):
            deploy_hits += 1
    if profile.startswith("stellar"):
        if deploy_hits >= 4:
            findings.append(F("DOC-006","Documentation","Deployment evidence","pass","info","README contains deployment details", profile=profile))
        else:
            findings.append(F("DOC-006","Documentation","Deployment evidence","fail","high",
                f"Only {deploy_hits}/5 deployment details found in README",
                "Add contract ID, deployer, tx hash, ledger, network.", profile=profile))
    else:
        findings.append(F("DOC-006","Documentation","Deployment evidence","skip","info","Not a Stellar profile", profile=profile))
    # Freshness (idea 11)
    arch_fresh = False
    if arch:
        import subprocess
        target = "ARCHITECTURE.md" if (root/"ARCHITECTURE.md").exists() else ("DESIGN.md" if (root/"DESIGN.md").exists() else "README.md")
        rc, out, _ = subprocess.run(["git","log","-1","--format=%ct",target], cwd=project, capture_output=True, text=True)
        arch_fresh = rc == 0
    findings.append(F("DOC-007","Documentation","Documentation freshness","pass" if arch_fresh or arch else "warn","low",
        "Documentation tracked in git" if arch_fresh else "Could not verify documentation freshness",
        "Keep architecture docs updated with code changes.", profile=profile))
    return findings
