# Project Prep fresh review

No code changes were made while producing this file. Current checks pass:
`python3 -m unittest discover -s tests` (4 tests, OK), `python3 -m compileall`,
and GitHub Actions CI on `main`.

## P0 — correctness / security

1. **YAML config is advertised but not parsed.**  
   `project_prep/utils.py:load_config` accepts `.project-prep.yaml/.yml` but returns `{}`.  
   Why it matters: users following docs with YAML get no suppressions.  
   One-line fix: either remove YAML from supported names or implement YAML parsing without adding a dependency.

2. **Path-based suppression matching is fragile.**  
   `project_prep/utils.py:apply_suppressions` checks `pattern in evidence`.  
   Why it matters: path rules only work when the file path happens to appear in evidence text.  
   One-line fix: store affected paths on findings or match against a dedicated `paths` field.

3. **Security scan is inconsistent for non-git projects.**  
   `project_prep/checks/security.py` uses `git_files(project) or []`, while hygiene falls back to all files.  
   Why it matters: secrets in a non-git project can be missed by SEC-001.  
   One-line fix: use the same file discovery policy in both checks.

## P1 — robustness / UX

4. **Action assumes consumer already uses Python 3.11.**  
   `action.yml` pins `python-version: "3.11"`.  
   Why it matters: consumers on other versions get a different runtime than their project.  
   One-line fix: make the Python version an input with a sensible default.

5. **No validation of `--ignore` IDs.**  
   `project_prep/cli.py` accepts arbitrary ignore values.  
   Why it matters: typos silently disable nothing or create confusion.  
   One-line fix: warn on unknown check IDs.

6. **Cargo/Rust checks can still run in untrusted repos if requested.**  
   `--run-builds` executes project build scripts.  
   Why it matters: RCE risk remains opt-in but easy to enable.  
   One-line fix: document and require an explicit `--trust-builds` confirmation.

7. **Score can hide a crashed check.**  
   `cli.py` records a failed `AUDIT-*` finding, but the message is the raw exception.  
   Why it matters: users may not know how to fix it.  
   One-line fix: include the check name and a concise remediation hint.

## P2 — maintainability

8. **`code.py` now warns on any TODO marker.**  
   `project_prep/checks/code.py` uses `if mock_hits:`.  
   Why it matters: normal TODOs can make the score noisy.  
   One-line fix: distinguish `TODO` from mock/placeholder markers.

9. **`stellar.py` test detection is broad.**  
   Any `.rs` file under a `tests` directory counts as contract tests.  
   Why it matters: non-test helper files can produce false positives.  
   One-line fix: require `#[test]` or a test module declaration.

10. **README profile list can drift from code.**  
    Profiles are documented manually in README.md.  
    Why it matters: new profiles may be missing from docs.  
    One-line fix: generate the profile list from `PROFILES` in docs or tests.

## Recommended next actions

1. Implement YAML support or remove it from accepted config names.
2. Add check-ID validation and better suppression diagnostics.
3. Keep `--run-builds` documented as trusted-repository only.
