from pathlib import Path
from .base import F
from project_prep import utils as U

MOCK_PATTERNS = [r"\bTODO\b", r"\bFIXME\b", r"\bHACK\b", r"\bplaceholder\b", r"\bstub\b", r"\bfake\b", r"\bdummy\b"]
TEST_DIRS = ["test","tests","__tests__","spec"]

def run(project, profile, options):
    findings=[]
    root=Path(project)
    # test files exist
    test_files=[]
    for d in TEST_DIRS:
        if (root/d).exists():
            for p in (root/d).rglob("*"):
                if p.is_file() and not p.is_symlink() and p.stat().st_size <= 1_000_000:
                    test_files.append(str(p.relative_to(root)))
    for pattern in ("*.test.*", "*_test.*"):
        for p in root.rglob(pattern):
            if p.is_file() and not p.is_symlink() and p.stat().st_size <= 1_000_000:
                test_files.append(str(p.relative_to(root)))
    test_files = sorted(set(test_files))
    if test_files:
        findings.append(F("CODE-001","Code quality","Real tests exist","pass","info",f"{len(test_files)} test file(s) found", profile=profile))
    else:
        findings.append(F("CODE-001","Code quality","Real tests exist","fail","high","No test files found","Add unit/integration tests.", profile=profile))
    # mock patterns in non-test code
    tracked = U.git_files(project)
    if not tracked:
        tracked = U.all_files(project)
    code_files = [f for f in tracked if not any(t in f for t in TEST_DIRS) and not f.endswith(".md")]
    mock_hits = U.grep_files(project, MOCK_PATTERNS, code_files if code_files else tracked)
    # filter obvious test-only
    mock_hits = [(f,m) for f,m in mock_hits]
    if mock_hits:
        findings.append(F("CODE-002","Code quality","No mock implementations in production","warn","medium",
            f"Found {len(mock_hits)} TODO/mock markers in non-test code","Replace mocks with real implementations.", paths=[f for f,_ in mock_hits], profile=profile))
    else:
        findings.append(F("CODE-002","Code quality","No mock implementations in production","pass","info","No significant mock markers", profile=profile))
    # dead code heuristic: commented code blocks
    commented = U.grep_files(project, [r"^\s*//.*[;{}]$"], code_files if code_files else tracked)
    if len(commented) > 20:
        findings.append(F("CODE-003","Code quality","No dead code","warn","low",f"{len(commented)} commented code lines","Remove dead code.", paths=[f for f,_ in commented], profile=profile))
    else:
        findings.append(F("CODE-003","Code quality","No dead code","pass","info","No significant dead code", profile=profile))
    # error handling
    err_patterns = [r"try\s*{", r"except", r"catch\s*\(", r"Result<", r"if err", r"if.*error"]
    err_hits = U.grep_files(project, err_patterns, code_files if code_files else tracked)
    if err_hits:
        findings.append(F("CODE-004","Code quality","Error handling","pass","info",f"{len(err_hits)} error-handling sites", profile=profile))
    else:
        findings.append(F("CODE-004","Code quality","Error handling","warn","medium","No obvious error handling","Add try/catch and error responses.", profile=profile))
    # type safety
    any_hits = U.grep_files(project, [r":\s*any\b", r"\bdynamic\b"], code_files if code_files else tracked)
    if len(any_hits) > 10:
        findings.append(F("CODE-005","Code quality","Type safety","warn","medium",f"{len(any_hits)} untyped usages","Reduce any/dynamic usage.", profile=profile))
    else:
        findings.append(F("CODE-005","Code quality","Type safety","pass","info","Type usage looks acceptable", profile=profile))
    return findings
