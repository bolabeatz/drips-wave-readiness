import json, os

def to_json(result):
    return json.dumps({
        "project": result.project,
        "profile": result.profile,
        "score": result.score,
        "recommendation": result.recommendation,
        "passed": result.passed,
        "failed": result.failed,
        "warned": result.warned,
        "findings": [f.to_dict() for f in result.findings],
    }, indent=2)

def to_sarif(result):
    rules = []
    results = []
    for f in result.findings:
        if f.status in ("pass","skip"):
            continue
        results.append({
            "ruleId": f.id,
            "level": "error" if f.status == "fail" else "warning",
            "message": {"text": f.message},
            "locations": [{"physicalLocation": {"artifactLocation": {"uri": "."}}}],
        })
        rules.append({"id": f.id, "name": f.title, "shortDescription": {"text": f.title}})
    return json.dumps({
        "version": "2.1.0",
        "$schema": "https://json.schemastore.org/sarif-2.1.0.json",
        "runs": [{"tool": {"driver": {"name": "project-prep", "rules": rules}}, "results": results}],
    }, indent=2)

def to_markdown(result):
    lines = [f"# Project Prep Readiness Report", "", f"Project: {result.project}", f"Profile: {result.profile}", "", f"Score: {result.score:.0f}% ({result.passed} passing, {result.failed} failing, {result.warned} warnings)", f"Recommendation: {result.recommendation}", ""]
    for status, label in (("fail","Failing"),("warn","Warnings"),("pass","Passing")):
        items = [f for f in result.findings if f.status == status]
        if items:
            lines.append(f"## {label}")
            for f in items:
                lines.append(f"- **{f.id} {f.title}** — {f.message}" + (f" Fix: {f.fix}" if f.fix and status != "pass" else ""))
            lines.append("")
    return "\n".join(lines)
