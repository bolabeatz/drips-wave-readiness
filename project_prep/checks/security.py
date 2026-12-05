from pathlib import Path
from .base import F
from project_prep import utils as U

def run(project, profile, options):
    findings=[]
    root=Path(project)
    tracked = U.git_files(project)
    if not tracked:
        tracked = U.all_files(project)
    code_files = [f for f in tracked if not f.endswith(".md")] or tracked
    # secrets in env vars not code
    secret_hits = U.grep_files(project, [r"sk_[A-Za-z0-9]{20,}", r"ghp_[A-Za-z0-9]{36}", r"-----BEGIN.*PRIVATE KEY-----"], code_files)
    if secret_hits:
        ev = "; ".join(f for f, _ in secret_hits[:5])
        findings.append(F("SEC-001","Security","Secrets in environment variables","fail","critical",f"{len(secret_hits)} hardcoded secret(s)","Move secrets to env vars.",evidence=ev,paths=[f for f,_ in secret_hits],profile=profile))
    else:
        findings.append(F("SEC-001","Security","Secrets in environment variables","pass","info","No hardcoded secrets",profile=profile))
    # .env ignored
    gi = root/".gitignore"
    env_ignored = gi.exists() and ".env" in gi.read_text(errors="ignore")
    findings.append(F("SEC-002","Security",".env files gitignored","pass" if env_ignored else "fail","high",
        ".env ignored" if env_ignored else ".env not ignored","Add .env to .gitignore.",profile=profile))
    # CORS
    cors_hits = U.grep_files(project, [r"CORS", r"Access-Control-Allow-Origin"], code_files)
    if cors_hits:
        findings.append(F("SEC-003","Security","CORS configured","pass","info","CORS references found",profile=profile))
    else:
        findings.append(F("SEC-003","Security","CORS configured","warn","low","No CORS configuration found","Configure CORS if web app.",profile=profile))
    # Auth
    auth_hits = U.grep_files(project, [r"auth", r"getUser", r"session", r"jwt"], code_files)
    if auth_hits:
        findings.append(F("SEC-004","Security","Auth implemented","pass","info","Auth references found",profile=profile))
    else:
        findings.append(F("SEC-004","Security","Auth implemented","warn","low","No auth references found","Implement auth if handling user data.",profile=profile))
    # Kinlock-derived security checks (idea 2)
    # CSP wildcards
    csp_hits = U.grep_files(project, [r"https://\*\.", r"Access-Control-Allow-Origin.*\*"], code_files)
    if csp_hits:
        findings.append(F("SEC-005","Security","No wildcard CSP/origins","fail","high",f"{len(csp_hits)} wildcard origin(s)","Replace wildcards with exact origins.",profile=profile))
    else:
        findings.append(F("SEC-005","Security","No wildcard CSP/origins","pass","info","No wildcard origins found",profile=profile))
    # Rate limiting
    rl_hits = U.grep_files(project, [r"rate.?limit", r"RateLimit", r"429"], code_files)
    if rl_hits:
        findings.append(F("SEC-006","Security","Rate limiting","pass","info","Rate limiting references found",profile=profile))
    else:
        findings.append(F("SEC-006","Security","Rate limiting","warn","medium","No rate limiting found","Add rate limiting to public APIs.",profile=profile))
    # Proxy IP trust
    proxy_hits = U.grep_files(project, [r"trustProxy", r"X-Forwarded-For", r"x-forwarded-for"], code_files)
    if proxy_hits:
        findings.append(F("SEC-007","Security","Proxy IP handling","pass","info","Proxy trust handling found",profile=profile))
    else:
        findings.append(F("SEC-007","Security","Proxy IP handling","skip","info","No proxy handling found (may be N/A)","",profile=profile))
    # Timelock upgrades
    timelock_hits = U.grep_files(project, [r"timelock", r"propose_upgrade", r"cancel_upgrade"], code_files)
    if timelock_hits:
        findings.append(F("SEC-008","Security","Upgrade timelock","pass","info","Upgrade timelock references found",profile=profile))
    else:
        findings.append(F("SEC-008","Security","Upgrade timelock","skip","info","No upgrade logic found (may be N/A)","",profile=profile))
    # Secrets in logs
    log_hits = U.grep_files(project, [r"console\.log.*req\.", r"logger.*req\.(url|query|params)", r"print.*token"], code_files)
    if log_hits:
        findings.append(F("SEC-009","Security","No secrets in logs","fail","medium",f"{len(log_hits)} logging of request data","Avoid logging request URLs/queries/secrets.",profile=profile))
    else:
        findings.append(F("SEC-009","Security","No secrets in logs","pass","info","No obvious secret logging",profile=profile))
    # At-rest encryption
    enc_hits = U.grep_files(project, [r"AES-GCM", r"crypto.subtle", r"encrypt"], code_files)
    if enc_hits:
        findings.append(F("SEC-010","Security","At-rest encryption for sensitive data","pass","info","Encryption references found",profile=profile))
    else:
        findings.append(F("SEC-010","Security","At-rest encryption for sensitive data","warn","low","No encryption references","Consider encrypting sensitive local data.",profile=profile))
    # Semgrep
    workflow_text = "\n".join(p.read_text(errors="ignore") for p in (Path(project)/".github/workflows").glob("*.yml")) if (Path(project)/".github/workflows").exists() else ""
    semgrep = U.has_any(project, [".semgrep.yml", ".semgrep.yaml", "semgrep.yml"]) or ("semgrep" in workflow_text)
    findings.append(F("SEC-011","Security","Semgrep/security scanning","pass" if semgrep else "warn","low",
        "Security scanning configured" if semgrep else "No security scanning found","Add Semgrep or equivalent.",profile=profile))
    return findings
