from pathlib import Path
from .base import F
from drips_audit import utils as U

def run(project, profile, options):
    findings=[]
    root=Path(project)
    manifests = ["package.json","Cargo.toml","pubspec.yaml","pyproject.toml","go.mod"]
    found = [m for m in manifests if (root/m).exists()]
    if not found:
        findings.append(F("META-001","Metadata","Package metadata","warn","low","No manifest found","Add project manifest with name/description/version.", profile=profile))
    else:
        findings.append(F("META-001","Metadata","Package metadata","pass","info",f"Manifest(s): {', '.join(found)}", profile=profile))
    # GitHub metadata via gh (idea 6/19)
    if options.get("github"):
        import json, subprocess
        rc, out, _ = U.run_cmd(["gh","repo","view","--json","description,repositoryTopics"], cwd=project)
        if rc == 0:
            try:
                data=__import__("json").loads(out)
                desc = data.get("description") or ""
                topics = data.get("repositoryTopics") or []
                if desc and len(desc) > 10:
                    findings.append(F("META-002","Metadata","GitHub description","pass","info","Description set", profile=profile))
                else:
                    findings.append(F("META-002","Metadata","GitHub description","fail","low","Missing/short description","Set via gh repo edit --description.", profile=profile))
                if len(topics) >= 3:
                    findings.append(F("META-003","Metadata","GitHub topics","pass","info",f"{len(topics)} topics set", profile=profile))
                else:
                    findings.append(F("META-003","Metadata","GitHub topics","warn","low",f"Only {len(topics)} topics","Add at least 3 topics.", profile=profile))
            except Exception:
                findings.append(F("META-002","Metadata","GitHub metadata","warn","low","Could not parse gh output","", profile=profile))
        else:
            findings.append(F("META-002","Metadata","GitHub metadata","skip","info","gh CLI unavailable or not authenticated","", profile=profile))
    # Not an unmodified fork
    if (root/".git").exists():
        rc, out, _ = U.run_cmd(["git","config","--get","remote.origin.url"], cwd=project)
        findings.append(F("META-004","Metadata","Repository origin","pass","info",f"Origin: {out.strip() or 'unknown'}", profile=profile))
    return findings
