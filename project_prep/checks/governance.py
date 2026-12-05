import re
from pathlib import Path
from .base import F
from project_prep import utils as U

_VALID_NWO = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def run(project, profile, options):
    findings = []
    if not options.get("github"):
        findings.append(F("GOV-000", "Governance", "Governance checks", "skip", "info", "Use --github to enable", "Run with --github.", profile=profile))
        return findings
    repo = U.gh_json(["repo", "view", "--json", "nameWithOwner,defaultBranchRef"], cwd=project)
    if not repo or not repo.get("nameWithOwner"):
        findings.append(F("GOV-001", "Governance", "GitHub repository access", "skip", "info", "gh unavailable", "Authenticate gh.", profile=profile))
        return findings
    nwo = repo.get("nameWithOwner")
    if not isinstance(nwo, str) or not _VALID_NWO.match(nwo):
        findings.append(F("GOV-001", "Governance", "GitHub repository access", "skip", "info", "Invalid repository name", "Check gh repository context.", profile=profile))
        return findings
    owner, name = nwo.split("/", 1)
    default_branch = "main"
    ref = repo.get("defaultBranchRef")
    if isinstance(ref, dict) and ref.get("name"):
        default_branch = ref["name"]
    bp = U.gh_json(["api", f"repos/{owner}/{name}/branches/{default_branch}/protection"])
    if bp:
        findings.append(F("GOV-001", "Governance", "Branch protection", "pass", "info", "Branch protection enabled", profile=profile))
    else:
        findings.append(F("GOV-001", "Governance", "Branch protection", "warn", "medium", "Branch protection not detected", "Enable branch protection.", profile=profile))
    envs = U.gh_json(["api", f"repos/{owner}/{name}/environments"])
    env_list = envs.get("environments", []) if isinstance(envs, dict) else []
    if env_list:
        findings.append(F("GOV-002", "Governance", "Protected environments", "pass", "info", f"{len(env_list)} environment(s)", profile=profile))
    else:
        findings.append(F("GOV-002", "Governance", "Protected environments", "warn", "low", "No environments found", "Add protected environments for releases.", profile=profile))
    rulesets = U.gh_json(["api", f"repos/{owner}/{name}/rulesets"])
    tag_rules = [r for r in (rulesets or []) if isinstance(r, dict) and r.get("target") == "tag"] if isinstance(rulesets, list) else []
    if tag_rules:
        findings.append(F("GOV-003", "Governance", "Tag protection rulesets", "pass", "info", f"{len(tag_rules)} tag ruleset(s)", profile=profile))
    else:
        findings.append(F("GOV-003", "Governance", "Tag protection rulesets", "warn", "low", "No tag rulesets", "Protect release tags.", profile=profile))
    return findings
