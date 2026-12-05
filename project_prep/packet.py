from project_prep.models import AuditResult

def generate(result: AuditResult) -> str:
    lines = ["# Project Prep Submission Packet", "", f"Project: {result.project}", f"Profile: {result.profile}", f"Score: {result.score:.0f}% — {result.recommendation}", ""]
    lines.append("## Readiness summary")
    lines.append(f"- Passing: {result.passed}")
    lines.append(f"- Failing: {result.failed}")
    lines.append(f"- Warnings: {result.warned}")
    lines.append("")
    lines.append("## Failing checks")
    for f in result.findings:
        if f.status == "fail":
            lines.append(f"- {f.id} {f.title}: {f.message}. Fix: {f.fix}")
    lines.append("")
    lines.append("## Warnings")
    for f in result.findings:
        if f.status == "warn":
            lines.append(f"- {f.id} {f.title}: {f.message}")
    lines.append("")
    lines.append("## Deployment evidence")
    for f in result.findings:
        if f.category == "Deployment":
            lines.append(f"- {f.id}: {f.message}")
    lines.append("")
    lines.append("## Test evidence")
    for f in result.findings:
        if f.category in ("Code quality","Test quality"):
            lines.append(f"- {f.id}: {f.message}")
    return "\n".join(lines)
