import argparse
import sys
from pathlib import Path
from .models import AuditResult, Finding
import project_prep.profiles as profiles
from .profiles import categories_for
from . import utils as U
from .reporters import to_json, to_sarif, to_markdown
from .packet import generate as packet_generate
from .fixer import apply_fixes

CHECK_MODULES = {
    "hygiene": "project_prep.checks.hygiene",
    "docs": "project_prep.checks.docs",
    "code": "project_prep.checks.code",
    "test_quality": "project_prep.checks.test_quality",
    "ci": "project_prep.checks.ci",
    "stellar": "project_prep.checks.stellar",
    "metadata": "project_prep.checks.metadata",
    "security": "project_prep.checks.security",
    "supply_chain": "project_prep.checks.supply_chain",
    "runtime": "project_prep.checks.runtime",
    "governance": "project_prep.checks.governance",
    "freshness": "project_prep.checks.freshness",
    "licenses": "project_prep.checks.licenses",
    "deployment": "project_prep.checks.deployment",
}

def load_module(name):
    import importlib
    return importlib.import_module(name)

def run_audit(project, profile, options):
    findings = []
    for cat in categories_for(profile):
        try:
            mod = load_module(CHECK_MODULES[cat])
            findings.extend(mod.run(project, profile, options))
        except Exception as exc:  # keep one broken check from aborting the audit
            findings.append(Finding(
                id=f"AUDIT-{cat.upper()}",
                category="Audit",
                title=f"{cat} check failed",
                status="fail",
                severity="high",
                message=str(exc),
                fix="Fix the check error and rerun the audit.",
                profile=profile,
            ))
    U.apply_suppressions(findings, project, options, config_path=options.get("config"))
    applicable = [f for f in findings if f.status in ("pass", "fail")]
    passed = sum(1 for f in applicable if f.status == "pass")
    score = (passed / len(applicable) * 100) if applicable else 0.0
    if score >= 90:
        rec = "READY"
    elif score >= 70:
        rec = "NEEDS WORK"
    else:
        rec = "NOT READY"
    return AuditResult(project=str(Path(project).resolve()), profile=profile, findings=findings, score=score, recommendation=rec)

def main(argv=None):
    parser = argparse.ArgumentParser(prog="project-prep", description="Audit a project for general readiness.")
    parser.add_argument("project", nargs="?", default=".", help="Project path")
    parser.add_argument("--profile", default="generic", choices=list(profiles.PROFILES.keys()))
    parser.add_argument("--format", default="text", choices=["text","json","sarif","markdown"])
    parser.add_argument("--output", help="Write report to file")
    parser.add_argument("--history", action="store_true", help="Scan git history for secrets")
    parser.add_argument("--github", action="store_true", help="Query GitHub metadata/governance")
    parser.add_argument("--fix", action="store_true", help="Apply safe fixes")
    parser.add_argument("--run-builds", action="store_true", help="Run project build commands (may execute build scripts)")
    parser.add_argument("--ignore", action="append", default=[], help="Ignore a check ID; repeat or pass comma-separated IDs")
    parser.add_argument("--config", help="Path to a .project-prep.json configuration file")
    parser.add_argument("--packet", action="store_true", help="Generate submission packet")
    parser.add_argument("--packet-output", help="Write submission packet to file")
    parser.add_argument("--fail-under", type=float, default=70.0, help="Fail if score below this")
    args = parser.parse_args(argv)

    options = {"history": args.history, "github": args.github, "run_builds": args.run_builds, "ignore": args.ignore, "config": args.config}
    result = run_audit(args.project, args.profile, options)

    if args.fix:
        created = apply_fixes(args.project, result.findings)
        print("Created:", ", ".join(created) if created else "no missing template files")

    if args.format == "json":
        report = to_json(result)
    elif args.format == "sarif":
        report = to_sarif(result)
    elif args.format == "markdown":
        report = to_markdown(result)
    else:
        report = to_markdown(result)

    if args.output:
        Path(args.output).write_text(report)
        print(f"Wrote report to {args.output}")
    else:
        print(report)

    if args.packet:
        pkt = packet_generate(result)
        if args.packet_output:
            Path(args.packet_output).write_text(pkt)
            print(f"Wrote packet to {args.packet_output}")
        else:
            print("\n" + pkt)

    # exit code
    if result.score < args.fail_under:
        sys.exit(1)
    sys.exit(0)

if __name__ == "__main__":
    main()
