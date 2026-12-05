from pathlib import Path
from .base import F
from project_prep import utils as U

def run(project, profile, options):
    findings=[]
    root=Path(project)
    tracked = U.git_files(project) or []
    code_files = [f for f in tracked if not f.endswith(".md")]
    # health endpoint
    health_hits = U.grep_files(project, [r"/health", r"healthCheck", r"health_check"], code_files)
    if health_hits:
        findings.append(F("RT-001","Runtime","Health endpoint","pass","info","Health endpoint references found",profile=profile))
    else:
        findings.append(F("RT-001","Runtime","Health endpoint","warn","low","No health endpoint found","Add /health endpoint.",profile=profile))
    # error handling
    err_hits = U.grep_files(project, [r"try\s*{", r"except", r"catch\s*\(", r"Result<"], code_files)
    if err_hits:
        findings.append(F("RT-002","Runtime","Graceful error handling","pass","info",f"{len(err_hits)} error-handling sites",profile=profile))
    else:
        findings.append(F("RT-002","Runtime","Graceful error handling","warn","medium","No obvious error handling","Add error handling.",profile=profile))
    # CORS
    cors_hits = U.grep_files(project, [r"CORS", r"Access-Control"], code_files)
    if cors_hits:
        findings.append(F("RT-003","Runtime","CORS configured","pass","info","CORS references found",profile=profile))
    else:
        findings.append(F("RT-003","Runtime","CORS configured","warn","low","No CORS configuration","Configure CORS.",profile=profile))
    # auth
    auth_hits = U.grep_files(project, [r"auth", r"session", r"jwt", r"getUser"], code_files)
    if auth_hits:
        findings.append(F("RT-004","Runtime","Authentication","pass","info","Auth references found",profile=profile))
    else:
        findings.append(F("RT-004","Runtime","Authentication","warn","low","No auth references","Implement auth if handling user data.",profile=profile))
    return findings
