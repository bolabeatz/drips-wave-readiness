from pathlib import Path
import re
from .base import F
from project_prep import utils as U

def run(project, profile, options):
    findings=[]
    root=Path(project)
    # deployment record
    deploy_records = list(root.rglob("deployments/*.json")) + list(root.rglob("*deployment*.json"))
    if deploy_records:
        findings.append(F("DEP-001","Deployment","Deployment record","pass","info",f"{len(deploy_records)} deployment record(s)",profile=profile))
    else:
        if profile.startswith("stellar"):
            findings.append(F("DEP-001","Deployment","Deployment record","fail","high","No deployment record found","Add deployments/testnet.json with contract details.",profile=profile))
        else:
            findings.append(F("DEP-001","Deployment","Deployment record","skip","info","No deployment record (may be N/A)","",profile=profile))
    # contract id format in README/records
    readme_path, readme = U.read_readme(project)
    contract_ids = re.findall(r"C[A-Z2-7]{55}", readme or "")
    if contract_ids:
        findings.append(F("DEP-002","Deployment","Contract ID documented","pass","info",f"{len(contract_ids)} contract ID(s) found",profile=profile))
    elif profile.startswith("stellar"):
        findings.append(F("DEP-002","Deployment","Contract ID documented","fail","high","No contract ID in README","Document contract ID.",profile=profile))
    else:
        findings.append(F("DEP-002","Deployment","Contract ID documented","skip","info","Not a Stellar profile","",profile=profile))
    # deployment capabilities (caps/admin) references
    cap_hits = U.grep_files(project, [r"set_caps", r"MAX_LOCK", r"max_lock", r"admin"], None)
    if cap_hits:
        findings.append(F("DEP-003","Deployment","Deployment capabilities documented","pass","info","Capability/admin references found",profile=profile))
    else:
        findings.append(F("DEP-003","Deployment","Deployment capabilities documented","warn","low","No capability references","Document deploy caps/admin if applicable.",profile=profile))
    return findings
