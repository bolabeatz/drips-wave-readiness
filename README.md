# Drips Wave Readiness Skill

A reusable skill to audit any project's readiness for a **Drips Wave (Stellar Wave)** submission. Checks all the criteria that commonly cause rejections and provides actionable fixes.

## What it checks

- **Repository hygiene** — LICENSE, CoC, CONTRIBUTING, CHANGELOG, .gitignore, no committed secrets
- **Documentation** — README, architecture docs, env vars, API docs
- **Code quality** — real tests, no mocks in production, no dead code, error handling, type safety
- **CI/CD** — GitHub Actions, tests on PR, build verification, linting
- **Stellar-specific** — contract deployed to testnet, contract ID documented, WASM build, no Docker
- **Project metadata** — package metadata, GitHub description, topics
- **Security** — secrets in env vars, .env gitignored, CORS, auth

## Installation

### Option 1: Copy into your project

```bash
git clone https://github.com/bolabeatz/drips-wave-readiness.git
cp drips-wave-readiness/SKILL.md /path/to/your-project/.claude/skills/drips-wave-readiness.md
```

### Option 2: Install globally

```bash
git clone https://github.com/bolabeatz/drips-wave-readiness.git
cp drips-wave-readiness/SKILL.md ~/.claude/skills/drips-wave-readiness.md
```

### Option 3: Use as a reference

Read `SKILL.md` directly and apply the checks manually.

## Usage

In any project, say:

> "Run the drips-wave-readiness skill on this project"

The skill will scan the project and produce a readiness report with:
- Passing checks (✅)
- Failing checks with specific fixes (❌)
- Warnings (⚠️)
- Overall score and recommendation

## Templates

The `templates/` directory contains starter files you can copy into your project:

| Template | Description |
|----------|-------------|
| `LICENSE-MIT` | MIT license |
| `CODE_OF_CONDUCT.md` | Contributor Covenant |
| `CONTRIBUTING.md` | Contribution guide |
| `.gitignore-stellar` | Stellar/Soroban .gitignore |
| `github-workflows/ci.yml` | Basic CI workflow |
| `github-workflows/deploy.yml` | Deployment workflow |

## Automated checks

The `checks/` directory contains shell scripts for quick verification:

```bash
cd /path/to/your-project
for f in /path/to/drips-wave-readiness/checks/*.sh; do bash "$f"; done
```

## License

MIT
## Automated audit (CLI)

This repository now includes a runnable auditor:

```bash
python3 -m drips_audit.cli /path/to/project --profile stellar-soroban
```

Options:

- `--profile`: `generic`, `stellar-soroban`, `nextjs-workers`, `node-api`, `cli`
- `--format`: `text`, `json`, `sarif`, `markdown`
- `--history`: scan git history for secrets
- `--github`: query GitHub metadata and governance
- `--fix`: create missing hygiene files from templates
- `--packet`: generate a submission packet
- `--fail-under`: minimum passing score (default 70)

Exit status is non-zero when the score is below `--fail-under`, so it can gate CI.
