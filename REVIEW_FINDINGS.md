# project-prep review findings

No code changes were made while producing this file. Items are ranked by
production/security risk. This repository has no authentication, payment, or
user-data runtime code; the closest "user data" surface is secret scanning and
report output, so those are ranked first.

## P0 — security / data leakage

1. **Secret scan leaks matched secrets into reports and CI logs.**  
   `project_prep/checks/hygiene.py:57-59` builds `evidence` from the matched secret text.  
   Why it matters: an audit tool intended to find secrets can publish them in JSON/SARIF/Markdown output.  
   One-line fix: redact matches (store only file path + pattern name, never `m.group(0)`).

2. **GitHub Action input injection.**  
   `action.yml:18` interpolates `${{ inputs.profile }}` and `${{ inputs.fail-under }}` directly into a shell command.  
   Why it matters: a malicious/odd input can execute arbitrary shell commands in consumer workflows.  
   One-line fix: pass inputs through environment variables or validate them before use.

3. **Supply-chain inconsistency: tag-pinned actions.**  
   `.github/workflows/ci.yml:13,16` and `action.yml:15` use `actions/checkout@v4` and `actions/setup-python@v5`.  
   Why it matters: the tool warns other projects about unpinned actions while using mutable tags itself.  
   One-line fix: pin both actions to full commit SHAs.

4. **Remote code execution while auditing untrusted repositories.**  
   `project_prep/checks/stellar.py:26` runs `cargo build` in the target project.  
   Why it matters: Cargo build scripts can execute arbitrary code during an audit.  
   One-line fix: make build checks opt-in (`--no-build`) or run them in an isolated/sandboxed mode.

5. **Path traversal / symlink reads.**  
   `project_prep/utils.py:29-35` follows paths from `git ls-files` or `rglob("*")` without ensuring they stay inside the project.  
   Why it matters: a symlinked tracked file can cause the auditor to read files outside the target project.  
   One-line fix: resolve each path and skip it unless it is inside the project root.

6. **GitHub owner/name injection into API path.**  
   `project_prep/checks/governance.py:19` interpolates `owner/name` into `repos/{owner}/{name}/...`.  
   Why it matters: unexpected repository metadata could alter the requested API path.  
   One-line fix: validate `owner/name` against `^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$` before use.

7. **Secret-containing report output is not redacted anywhere.**  
   `project_prep/checks/hygiene.py:57` and `project_prep/reporters.py:3-13` propagate evidence into all output formats.  
   Why it matters: JSON/SARIF/Markdown reports can carry discovered secrets to artifact storage.  
   One-line fix: redact evidence in `Finding.to_dict()` or in each reporter.

## P1 — likely production breakage

8. **One failing check aborts the whole audit.**  
   `project_prep/cli.py:31-35` calls `mod.run()` without exception handling.  
   Why it matters: one unreadable file or subprocess error prevents any report.  
   One-line fix: wrap each check in `try/except` and record the failure as a finding.

9. **Cargo timeout can leave child processes running.**  
   `project_prep/utils.py:4-9` uses `subprocess.run(timeout=...)`.  
   Why it matters: on timeout only the parent is killed; build processes can linger.  
   One-line fix: start a process group and call `os.killpg` on timeout.

10. **Git history scan loads all patches into memory.**  
    `project_prep/utils.py:63-65` runs `git log -200 -p --all`.  
    Why it matters: large repositories can exhaust memory or time out.  
    One-line fix: stream `git log` output or lower/cap the commit count and output size.

11. **Governance checks assume the default branch is `main`.**  
    `project_prep/checks/governance.py:19-33` queries `branches/main/protection`.  
    Why it matters: repositories whose default branch is not `main` get false warnings.  
    One-line fix: query the repository's default branch first.

12. **False positive: any `tests` directory passes contract test check.**  
    `project_prep/checks/stellar.py:18-20` includes `root.rglob("tests")` directories.  
    Why it matters: an empty `tests/` directory is reported as having tests.  
    One-line fix: require at least one `*_test.rs` or `tests/*.rs` file.

13. **False positive build-artifact detection.**  
    `project_prep/checks/hygiene.py:63-72` uses substring checks such as `pat in rel`.  
    Why it matters: ordinary filenames containing `.wasm` can be reported as artifacts.  
    One-line fix: use `fnmatch` against the full relative path.

14. **Secret history findings are not actionable.**  
    `project_prep/checks/hygiene.py:82-84` counts matches but records no commit.  
    Why it matters: users cannot locate or rotate the exposed secret.  
    One-line fix: include the commit hash and file path for each hit.

15. **CI self-audit cannot fail.**  
    `.github/workflows/ci.yml:34-35` runs with `--fail-under 0`.  
    Why it matters: regressions in the auditor itself will not fail CI.  
    One-line fix: set `--fail-under 70`.

16. **Score is 100 when no checks are applicable.**  
    `project_prep/cli.py:37-39` returns 100.0 for an empty applicable set.  
    Why it matters: a broken/empty audit looks perfect.  
    One-line fix: return 0.0 when there are no applicable findings.

17. **Fix mode writes files without considering findings.**  
    `project_prep/fixer.py:76-84` writes every template if missing, regardless of audit result.  
    Why it matters: `--fix` can add unrelated files to a project.  
    One-line fix: only create files corresponding to failed findings.

18. **Fixer templates drift from `templates/`.**  
    `project_prep/fixer.py:3-74` duplicates template content.  
    Why it matters: two sources of truth will diverge.  
    One-line fix: load templates from the repository `templates/` directory.

19. **Governance check assumes `main` branch.**  
    `project_prep/checks/governance.py:19` hard-codes `branches/main/protection`.  
    Why it matters: default-branch repositories are misreported.  
    One-line fix: resolve the default branch before querying protection.

20. **Non-git projects trigger a full filesystem scan.**  
    `project_prep/utils.py:28-29` falls back to `Path.rglob("*")` when `git ls-files` fails.  
    Why it matters: secret scanning can read `.env`, dependency directories, and huge files.  
    One-line fix: skip file-content checks when the project is not a git repository.

## P2 — maintainability / simplification

21. **Remove duplicated/unused imports.**  
    `project_prep/cli.py:1` imports unused `os`; `project_prep/reporters.py:1` imports unused `os`; `project_prep/models.py:2` imports unused `Optional`; `project_prep/models.py:4` defines unused `STATUSES`.  
    Why it matters: noise hides real dependencies.  
    One-line fix: delete the unused imports/constants.

22. **Replace `__import__` with normal imports.**  
    `project_prep/checks/stellar.py:13`, `project_prep/checks/docs.py` (subprocess), `project_prep/checks/freshness.py:15`, `project_prep/checks/test_quality.py:18`, `project_prep/checks/metadata.py:24`, `project_prep/cli.py:51`.  
    Why it matters: dynamic imports obscure dependencies and complicate type checking.  
    One-line fix: move these imports to module top level.

23. **Consolidate overlapping checks.**  
    `runtime.py`, `security.py`, `freshness.py`, and `docs.py` repeat health/CORS/auth/documentation checks.  
    Why it matters: duplicate findings and maintenance cost.  
    One-line fix: keep one owner per check and remove duplicates.

24. **Remove heuristic checks that add noise without value.**  
    `code.py:32` uses an arbitrary `> 5` threshold; `security.py:28` treats any `auth` substring as auth; `deployment.py:28` treats any `admin` reference as capability evidence.  
    Why it matters: false positives reduce trust in the score.  
    One-line fix: remove or tighten these low-signal checks.

25. **Add `__main__.py`.**  
    The package has no `project_prep/__main__.py`.  
    Why it matters: `python -m project_prep` does not work.  
    One-line fix: add `from .cli import main; main()`.

26. **Document installation and CLI usage.**  
    `README.md` does not mention `pip install -e .` or JSON/SARIF/packet examples.  
    Why it matters: the new CLI is not discoverable.  
    One-line fix: add an installation and usage section.

27. **Update `CHANGELOG.md` for the CLI.**  
    `CHANGELOG.md` only mentions hygiene files.  
    Why it matters: release notes omit the main feature.  
    One-line fix: add an entry for the runnable auditor.

28. **Expand tests beyond three cases.**  
    `tests/test_basic.py` only tests fix mode, JSON output, and packet generation.  
    Why it matters: most checks and exit-code behavior are untested.  
    One-line fix: add fixtures for pass/fail profiles and assert exit codes.

29. **Improve SARIF location data.**  
    `project_prep/reporters.py:25` uses `"."` for every result.  
    Why it matters: findings cannot be mapped to files in code scanning.  
    One-line fix: include the finding's evidence path when available.

30. **Make `to_dict` redact evidence.**  
    `project_prep/models.py:18-19` serializes evidence verbatim.  
    Why it matters: secrets can leak through every output format.  
    One-line fix: redact evidence in `to_dict()`.

## Recommended first actions

1. Fix item 1 before running the auditor on any real repository.
2. Fix items 2, 3, and 4 before publishing the GitHub Action.
3. Fix items 8, 16, and 20 before relying on CI gating.
