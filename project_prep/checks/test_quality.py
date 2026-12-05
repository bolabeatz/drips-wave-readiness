import re
from pathlib import Path
from .base import F
from project_prep import utils as U

PLACEHOLDERS = [r"pass\s*$", r"TODO", r"assert True", r"expect\(true\)\.toBe\(true\)", r"it\(['\"]placeholder"]

def run(project, profile, options):
    findings=[]
    root=Path(project)
    test_files=[]
    for p in root.rglob("*"):
        if not p.is_file() or p.is_symlink() or p.stat().st_size > 1_000_000:
            continue
        if (".test." in p.name or "_test." in p.name or any(part in {"test", "tests", "__tests__", "spec"} for part in p.parts)):
            test_files.append(p)
    if not test_files:
        findings.append(F("TST-001","Test quality","Test files","fail","high","No test files","Add tests.", profile=profile))
        return findings
    placeholder_count=0
    assertion_count=0
    for p in test_files:
        text=U.read_text(p)
        for pat in PLACEHOLDERS:
            placeholder_count += len(re.findall(pat, text))
        assertion_count += text.count("assert") + text.count("expect(") + text.count("should")
    if placeholder_count > 0:
        findings.append(F("TST-002","Test quality","No placeholder tests","warn","medium",f"{placeholder_count} placeholder-like assertions","Replace placeholders with real assertions.", profile=profile))
    else:
        findings.append(F("TST-002","Test quality","No placeholder tests","pass","info","No obvious placeholder tests", profile=profile))
    if assertion_count >= len(test_files):
        findings.append(F("TST-003","Test quality","Assertions present","pass","info",f"{assertion_count} assertions across {len(test_files)} files", profile=profile))
    else:
        findings.append(F("TST-003","Test quality","Assertions present","fail","high","Too few assertions","Add meaningful assertions.", profile=profile))
    # coverage files
    cov = U.has_any(project, ["coverage","coverage.xml","lcov.info",".nyc_output"])
    findings.append(F("TST-004","Test quality","Coverage artifacts","pass" if cov else "warn","low",
        "Coverage artifacts present" if cov else "No coverage artifacts found","Consider adding coverage reporting.", profile=profile))
    return findings
