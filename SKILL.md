# Drips Wave Readiness Skill

## Purpose

Audit any project's readiness for a **Drips Wave (Stellar Wave)** submission. This skill checks all the criteria that commonly cause rejections and provides actionable fixes.

## When to use

Invoke this skill when:
- Preparing a project for a Drips Wave submission
- After a rejection, to identify what needs fixing
- As a pre-submission checklist
- On any project to assess open-source readiness

## How to invoke

Say: "Run the drips-wave-readiness skill on this project" or "Audit this project for Drips Wave readiness."

## Audit process

Scan the project root and run through every check below. For each check, report:
- ✅ PASS — criterion met
- ❌ FAIL — criterion not met (with specific fix)
- ⚠️ WARN — partially met or could be improved

At the end, produce a summary with:
- Total score (passing / total checks)
- List of failing checks with fixes
- List of warnings
- Overall recommendation: READY / NOT READY / NEEDS WORK

---

## Category 1: Repository Hygiene

### 1.1 LICENSE file
- **Check:** Does `LICENSE` or `LICENSE.md` exist in the project root?
- **Pass:** File exists with a recognized open-source license (MIT, Apache-2.0, GPL-3.0, BSD-2/3-Clause)
- **Fail:** Missing or unrecognized license
- **Fix:** Add a `LICENSE` file. MIT is recommended for Stellar ecosystem projects. Use the template in `templates/LICENSE-MIT`.

### 1.2 Code of Conduct
- **Check:** Does `CODE_OF_CONDUCT.md` exist?
- **Pass:** File exists
- **Fail:** Missing
- **Fix:** Add a `CODE_OF_CONDUCT.md`. Use the Contributor Covenant template in `templates/CODE_OF_CONDUCT.md`.

### 1.3 Contributing guide
- **Check:** Does `CONTRIBUTING.md` exist?
- **Pass:** File exists with contribution guidelines
- **Fail:** Missing
- **Fix:** Add a `CONTRIBUTING.md` with: how to set up dev environment, how to run tests, PR process, code style.

### 1.4 Changelog
- **Check:** Does `CHANGELOG.md` or `CHANGES.md` exist?
- **Pass:** File exists with at least one entry
- **Fail:** Missing
- **Fix:** Add a `CHANGELOG.md` following Keep a Changelog format. Include at least the initial release entry.

### 1.5 .gitignore
- **Check:** Does `.gitignore` exist and cover common artifacts?
- **Pass:** Ignores: `node_modules/`, `build/`, `dist/`, `.env`, `*.wasm`, `target/`, `.dart_tool/`, `.idea/`, `__pycache__/`, `.next/`, `out/`
- **Fail:** Missing or incomplete
- **Fix:** Add comprehensive `.gitignore`. See `templates/.gitignore-stellar` for a Stellar/Soroban-focused template.

### 1.6 No committed secrets
- **Check:** Search for hardcoded secrets in tracked files
- **Patterns to search:**
  - API keys: `pk_`, `sk_`, `api_key`, `apikey`
  - Private keys: `0x[0-9a-f]{64}`, `-----BEGIN.*PRIVATE KEY-----`
  - Tokens: `ghp_`, `gho_`, `xoxb-`, `xoxp-`
  - Environment files: `.env`, `.env.local`, `.env.production` (should be gitignored)
- **Pass:** No secrets found in tracked files
- **Fail:** Secrets found
- **Fix:** Remove secrets from code, add to `.gitignore`, use environment variables or secret managers.

### 1.7 No committed build artifacts
- **Check:** Are build outputs committed?
- **Patterns:** `node_modules/`, `build/`, `dist/`, `out/`, `.next/`, `target/`, `*.wasm`, `*.js.map`
- **Pass:** No build artifacts in git history
- **Fail:** Build artifacts committed
- **Fix:** Remove from git tracking (`git rm -r --cached <path>`), add to `.gitignore`.

---

## Category 2: Documentation

### 2.1 README.md
- **Check:** Does `README.md` exist with substantial content?
- **Pass:** Contains: project description, setup instructions, how to run, how to test
- **Fail:** Missing or minimal (< 50 lines)
- **Fix:** Write a comprehensive README. Include: what the project does, prerequisites, installation, usage, testing, deployment.

### 2.2 README: testnet/deployment info (Stellar projects)
- **Check:** If the project uses Stellar/Soroban, does README include deployment details?
- **Pass:** Contains: contract ID, deployer address, transaction hash, ledger number, network (testnet/mainnet)
- **Fail:** Missing deployment info
- **Fix:** Add a "Deployment" or "Testnet" section with a table of contract details.

### 2.3 Architecture documentation
- **Check:** Does an architecture or design document exist?
- **Pass:** `ARCHITECTURE.md`, `DESIGN.md`, or equivalent exists
- **Fail:** Missing
- **Fix:** Add architecture documentation covering: system components, data flow, key decisions.

### 2.4 Environment variables documented
- **Check:** Are environment variables documented?
- **Pass:** `.env.example` exists, or README has an "Environment Variables" section
- **Fail:** Missing
- **Fix:** Create `.env.example` with all required variables (values empty or as placeholders). Document each in README.

### 2.5 API documentation (if applicable)
- **Check:** If the project has an API, is it documented?
- **Pass:** API docs exist (OpenAPI spec, markdown docs, or inline comments)
- **Fail:** API undocumented
- **Fix:** Add API documentation. At minimum, list endpoints, methods, request/response shapes.

---

## Category 3: Code Quality

### 3.1 Real tests exist
- **Check:** Are there test files?
- **Patterns:** `*.test.*`, `*_test.*`, `test/`, `tests/`, `__tests__/`, `spec/`
- **Pass:** Test files exist and contain actual test logic (not just `pass` or empty)
- **Fail:** No tests or only placeholder tests
- **Fix:** Add meaningful tests. At minimum: unit tests for core logic, integration tests for API endpoints.

### 3.2 No mock implementations in production
- **Check:** Search for mock/placeholder patterns in non-test code
- **Patterns:** `TODO`, `FIXME`, `HACK`, `XXX`, `mock`, `placeholder`, `stub`, `fake`, `dummy`, `hardcoded`
- **Pass:** No mock implementations in production code paths
- **Fail:** Mocks found
- **Fix:** Replace mocks with real implementations. If mocks are intentional (for testing), ensure they're in test files only.

### 3.3 No dead code
- **Check:** Search for commented-out code blocks, unused imports
- **Pass:** No significant dead code
- **Fail:** Dead code present
- **Fix:** Remove commented-out code and unused imports.

### 3.4 Error handling
- **Check:** Does the code handle errors gracefully?
- **Pass:** Try/catch blocks, error responses, graceful degradation
- **Fail:** Unhandled errors, bare `catch` blocks, no error responses
- **Fix:** Add error handling to all external calls, API endpoints, and user-facing operations.

### 3.5 Type safety
- **Check:** Is the code type-safe?
- **TypeScript:** No `any` types in production code (or minimal)
- **Dart/Flutter:** No `dynamic` in production code (or minimal)
- **Rust:** No `unsafe` blocks without justification
- **Pass:** Type-safe code
- **Fail:** Excessive use of untyped/any
- **Fix:** Add proper type annotations.

---

## Category 4: CI/CD

### 4.1 GitHub Actions workflow exists
- **Check:** Does `.github/workflows/` exist with at least one workflow?
- **Pass:** At least one workflow file exists
- **Fail:** No CI/CD
- **Fix:** Add a CI workflow. See `templates/github-workflows/ci.yml`.

### 4.2 Tests run on PR
- **Check:** Does a workflow run tests on pull requests?
- **Pass:** Workflow triggers on `pull_request` and runs tests
- **Fail:** No test automation
- **Fix:** Add test step to CI workflow.

### 4.3 Build verification on PR
- **Check:** Does a workflow verify the build on pull requests?
- **Pass:** Workflow builds the project on PR
- **Fail:** No build verification
- **Fix:** Add build step to CI workflow.

### 4.4 No failing checks on main
- **Check:** Are all checks on the main branch passing?
- **Pass:** All workflows green on main
- **Fail:** Failing checks
- **Fix:** Fix failing checks before submission.

### 4.5 Linting configured (if applicable)
- **Check:** Is a linter configured?
- **Pass:** Linter config exists (eslint, clippy, dart analyze, etc.)
- **Fail:** No linting
- **Fix:** Add linter configuration and a lint step in CI.

---

## Category 5: Stellar-Specific (if applicable)

### 5.1 Contract deployed to testnet
- **Check:** Is the Soroban contract deployed to testnet?
- **Pass:** Contract ID exists and is verifiable on Stellar Expert or Horizon
- **Fail:** Only local deployment
- **Fix:** Deploy to testnet using `stellar contract deploy`. Record the contract ID.

### 5.2 Contract ID documented
- **Check:** Is the contract ID in the README?
- **Pass:** Contract ID, deployer address, tx hash, and ledger are documented
- **Fail:** Missing
- **Fix:** Add a deployment table to README.

### 5.3 Contract has tests
- **Check:** Does the contract have tests?
- **Pass:** `cargo test` passes with at least one test
- **Fail:** No tests
- **Fix:** Add Rust tests for contract functions.

### 5.4 WASM build succeeds
- **Check:** Does `cargo build --target wasm32v1-none --release` succeed?
- **Pass:** Build succeeds without errors
- **Fail:** Build fails
- **Fix:** Fix compilation errors. Ensure `wasm32v1-none` target is used (not `wasm32-unknown-unknown`).

### 5.5 No Docker dependency
- **Check:** Does the build require Docker?
- **Pass:** Build works without Docker
- **Fail:** Docker required
- **Fix:** Remove Docker dependency. Use native toolchain.

### 5.6 Testnet RPC configured
- **Check:** Is the testnet RPC URL configured (not hardcoded to localhost)?
- **Pass:** Uses `https://soroban-testnet.stellar.org` or env var with default
- **Fail:** Hardcoded to localhost or missing
- **Fix:** Configure testnet RPC URL with environment variable fallback.

### 5.7 Friendbot funding (testnet)
- **Check:** For testnet accounts, is Friendbot used for funding?
- **Pass:** Testnet accounts funded via Friendbot
- **Fail:** Manual funding or mainnet funds used
- **Fix:** Use Friendbot for testnet account funding.

---

## Category 6: Project Metadata

### 6.1 Package metadata
- **Check:** Does `package.json`, `pubspec.yaml`, or `Cargo.toml` have required fields?
- **Pass:** Has: name, description, version, repository/homepage
- **Fail:** Missing metadata
- **Fix:** Add project metadata to the manifest file.

### 6.2 GitHub repo description
- **Check:** Is the repository description set on GitHub?
- **Pass:** Description is set and meaningful
- **Fail:** Empty or generic description
- **Fix:** Set via `gh repo edit --description "..."`.

### 6.3 GitHub repo topics
- **Check:** Are repository topics set?
- **Pass:** At least 3 relevant topics (e.g., `stellar`, `soroban`, `blockchain`)
- **Fail:** No topics
- **Fix:** Set via `gh repo edit --add-topic stellar --add-topic soroban`.

### 6.4 Not an unmodified fork
- **Check:** If the repo is a fork, has it been meaningfully modified?
- **Pass:** Original work or significant modifications
- **Fail:** Unmodified fork of another project
- **Fix:** Either make substantial changes or create a new repository.

---

## Category 7: Security

### 7.1 Secrets in environment variables
- **Check:** Are secrets stored in env vars, not code?
- **Pass:** No hardcoded secrets; uses `process.env`, `Deno.env.get`, or similar
- **Fail:** Hardcoded secrets
- **Fix:** Move secrets to environment variables. Use `.env` files (gitignored) for local dev.

### 7.2 .env files gitignored
- **Check:** Are `.env` files in `.gitignore`?
- **Pass:** `.env*` is in `.gitignore`
- **Fail:** `.env` files could be committed
- **Fix:** Add `.env*` to `.gitignore` (except `.env.example`).

### 7.3 CORS configured (web apps)
- **Check:** If web app, is CORS configured?
- **Pass:** CORS headers set appropriately
- **Fail:** Missing or overly permissive CORS
- **Fix:** Configure CORS for specific origins.

### 7.4 Auth implemented (if user data)
- **Check:** If the app handles user data, is auth implemented?
- **Pass:** Authentication and authorization present
- **Fail:** No auth for user data
- **Fix:** Implement auth (Sign in with Freebuff, OAuth, etc.).

---

## Scoring

| Score | Recommendation |
|-------|---------------|
| 90-100% | ✅ READY — submit with confidence |
| 70-89% | ⚠️ NEEDS WORK — fix failing checks, then resubmit |
| 50-69% | ❌ NOT READY — significant work needed |
| <50% | ❌ NOT READY — major gaps |

## Output format

```
## Drips Wave Readiness Report

Project: <name>
Date: <date>

### ✅ Passing (X/Y)
- [check name] — [brief note]

### ❌ Failing (X/Y)
- [check name] — [specific fix]

### ⚠️ Warnings (X)
- [check name] — [suggestion]

### Score: X% (X/Y passing, X warnings)
### Recommendation: READY / NOT READY / NEEDS WORK
```

## Templates

This skill includes templates in the `templates/` directory:
- `LICENSE-MIT` — MIT license template
- `CODE_OF_CONDUCT.md` — Contributor Covenant
- `CONTRIBUTING.md` — Contribution guide template
- `.gitignore-stellar` — Stellar/Soroban .gitignore
- `github-workflows/ci.yml` — Basic CI workflow
- `github-workflows/deploy.yml` — Deployment workflow template

## Checks (automated)

The `checks/` directory contains shell scripts for automated verification:
- `check-license.sh` — Verify LICENSE exists
- `check-gitignore.sh` — Verify .gitignore covers required patterns
- `check-ci.sh` — Verify GitHub Actions workflows exist
- `check-readme.sh` — Verify README has required sections

Run all: `for f in checks/*.sh; do bash "$f"; done`
---

## Automated audit

This skill is also available as a runnable auditor:

```bash
python3 -m drips_audit.cli /path/to/project --profile stellar-soroban
```

It implements the checks above plus extended checks for security, supply chain, test quality, deployment evidence, governance, runtime/observability, documentation freshness, and license compatibility. Use `--format json` or `--format sarif` for machine-readable output and `--packet` to generate a submission packet.
