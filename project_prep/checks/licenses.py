from pathlib import Path
from .base import F
from project_prep import utils as U

SPDX = ["MIT", "Apache-2.0", "GPL-3.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "MPL-2.0"]

def run(project, profile, options):
    findings=[]
    root=Path(project)
    lic = root/"LICENSE" if (root/"LICENSE").exists() else (root/"LICENSE.md" if (root/"LICENSE.md").exists() else None)
    if not lic:
        findings.append(F("LIC-001","Licenses","LICENSE file","fail","high","No LICENSE file","Add a license.",profile=profile))
        return findings
    text = lic.read_text(errors="ignore")
    spdx = next((s for s in SPDX if s in text), None)
    if spdx:
        findings.append(F("LIC-001","Licenses","LICENSE file","pass","info",f"License detected: {spdx}",profile=profile))
    else:
        findings.append(F("LIC-001","Licenses","LICENSE file","warn","medium","License present but SPDX not recognized","Use a standard license.",profile=profile))
    # third-party notices
    notices = U.has_any(project, ["NOTICE","THIRD_PARTY_NOTICES.md","licenses"])
    findings.append(F("LIC-002","Licenses","Third-party notices","pass" if notices else "warn","low",
        "Third-party notices present" if notices else "No third-party notices","Add NOTICE file if needed.",profile=profile))
    # dependency manifest license field
    for manifest in ["package.json","pyproject.toml","Cargo.toml"]:
        p = root/manifest
        if p.exists():
            txt = p.read_text(errors="ignore")
            if "license" in txt.lower():
                findings.append(F("LIC-003","Licenses","Manifest license field","pass","info",f"{manifest} has license field",profile=profile))
            else:
                findings.append(F("LIC-003","Licenses","Manifest license field","warn","low",f"{manifest} missing license field","Add license field.",profile=profile))
            break
    else:
        findings.append(F("LIC-003","Licenses","Manifest license field","skip","info","No supported manifest","Add manifest.",profile=profile))
    return findings
