import re
import shutil
from pathlib import Path

from .base import F
from project_prep import utils as U


def run(project, profile, options):
    findings = []
    if not profile.startswith("stellar"):
        return [F("STL-000", "Stellar", "Stellar checks", "skip", "info", "Not a Stellar profile", "", profile=profile)]
    root = Path(project)
    readme_path, readme = U.read_readme(project)
    text = readme or ""
    if re.search(r"contract\s*id", text, re.I) and re.search(r"testnet|mainnet", text, re.I):
        findings.append(F("STL-001", "Stellar", "Contract deployed to testnet", "pass", "info", "Deployment details in README", profile=profile))
    else:
        findings.append(F("STL-001", "Stellar", "Contract deployed to testnet", "fail", "high", "Missing contract ID/network in README", "Deploy and document contract ID.", profile=profile))
    rs_tests = [p for p in root.rglob("*.rs") if p.is_file() and ("tests" in p.parts or "test" in p.name)]
    if rs_tests:
        findings.append(F("STL-002", "Stellar", "Contract has tests", "pass", "info", "Rust tests found", profile=profile))
    else:
        findings.append(F("STL-002", "Stellar", "Contract has tests", "fail", "high", "No contract tests", "Add cargo tests.", profile=profile))
    if options.get("run_builds") and shutil.which("cargo"):
        rc, out, err = U.run_cmd(["cargo", "build", "--target", "wasm32v1-none", "--release"], cwd=project, timeout=300)
        if rc == 0:
            findings.append(F("STL-003", "Stellar", "WASM build succeeds", "pass", "info", "cargo build succeeded", profile=profile))
        else:
            findings.append(F("STL-003", "Stellar", "WASM build succeeds", "fail", "high", "WASM build failed", err[:200], profile=profile))
    else:
        findings.append(F("STL-003", "Stellar", "WASM build succeeds", "skip", "info", "Build checks disabled or cargo not installed", "Use --run-builds with Rust installed.", profile=profile))
    docker_files = U.has_any(project, ["Dockerfile", "docker-compose.yml", "docker-compose.yaml"])
    if docker_files:
        findings.append(F("STL-004", "Stellar", "No Docker dependency", "fail", "medium", "Docker files found", "Remove Docker dependency.", profile=profile))
    else:
        findings.append(F("STL-004", "Stellar", "No Docker dependency", "pass", "info", "No Docker files", profile=profile))
    rpc_hits = U.grep_files(project, [r"soroban-testnet.stellar.org", r"STELLAR_RPC", r"RPC_URL"], None)
    if rpc_hits:
        findings.append(F("STL-005", "Stellar", "Testnet RPC configured", "pass", "info", "RPC configuration found", profile=profile))
    else:
        findings.append(F("STL-005", "Stellar", "Testnet RPC configured", "warn", "low", "No RPC config found", "Configure testnet RPC URL.", profile=profile))
    fb = U.grep_files(project, [r"friendbot", r"friend_bot"], None)
    if fb:
        findings.append(F("STL-006", "Stellar", "Friendbot funding", "pass", "info", "Friendbot usage found", profile=profile))
    else:
        findings.append(F("STL-006", "Stellar", "Friendbot funding", "warn", "low", "No Friendbot usage", "Use Friendbot for testnet funding.", profile=profile))
    return findings
