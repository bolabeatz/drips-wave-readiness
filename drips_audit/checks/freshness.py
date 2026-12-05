from pathlib import Path
from .base import F
from drips_audit import utils as U

def run(project, profile, options):
    findings=[]
    root=Path(project)
    arch = U.has_any(project, ["ARCHITECTURE.md","DESIGN.md","docs/architecture.md"])
    if arch:
        findings.append(F("FRS-001","Freshness","Architecture docs present","pass","info","Architecture documentation found",profile=profile))
    else:
        findings.append(F("FRS-001","Freshness","Architecture docs present","warn","low","No architecture docs","Add architecture documentation.",profile=profile))
    # deployment table freshness via README
    readme_path, readme = U.read_readme(project)
    if readme and __import__("re").search(r"contract\s*id", readme, __import__("re").I):
        findings.append(F("FRS-002","Freshness","Deployment details documented","pass","info","Deployment details found",profile=profile))
    else:
        findings.append(F("FRS-002","Freshness","Deployment details documented","warn","low","No deployment details","Document deployment details.",profile=profile))
    return findings
