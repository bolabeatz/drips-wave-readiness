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

def apply_fixes(project, findings):
    root = Path(project)
    created = []
    for name, content in TEMPLATES.items():
        target = root / name
        if not target.exists():
            target.write_text(content)
            created.append(name)
    return created
