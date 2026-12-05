from pathlib import Path

TEMPLATES = {
    ".gitignore": """# Dependencies
node_modules/
vendor/
.dart_tool/

# Build outputs
build/
dist/
out/
.next/
target/
*.wasm
*.js.map

# Environment
.env
.env.local
.env.production
.env.*.local

# IDE
.idea/
.vscode/
*.swp

# OS
.DS_Store
Thumbs.db
""",
    "CODE_OF_CONDUCT.md": """# Contributor Covenant Code of Conduct

## Our Pledge

We as members, contributors, and leaders pledge to make participation in our community a harassment-free experience for everyone.

## Enforcement

Instances of abusive, harassing, or otherwise unacceptable behavior may be reported to the project maintainers.
""",
    "CONTRIBUTING.md": """# Contributing

Thank you for your interest in contributing.

## Development setup

1. Clone the repository
2. Install dependencies
3. Run tests

## Pull request process

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Open a pull request
""",
    "CHANGELOG.md": """# Changelog

## [Unreleased]

### Added
- Initial project setup
""",
    "SECURITY.md": """# Security Policy

## Reporting a vulnerability

Please report security issues privately to the maintainers.
""",
}

TEMPLATE_FINDINGS = {
    ".gitignore": "HYG-005",
    "CODE_OF_CONDUCT.md": "HYG-002",
    "CONTRIBUTING.md": "HYG-003",
    "CHANGELOG.md": "HYG-004",
    "SECURITY.md": "HYG-009",
}


def apply_fixes(project, findings=None):
    root = Path(project)
    statuses = {getattr(f, "id", None): getattr(f, "status", None) for f in (findings or [])}
    created = []
    for name, content in TEMPLATES.items():
        target = root / name
        if target.exists():
            continue
        finding_id = TEMPLATE_FINDINGS.get(name)
        if findings and finding_id and statuses.get(finding_id) == "pass":
            continue
        target.write_text(content)
        created.append(name)
    return created
