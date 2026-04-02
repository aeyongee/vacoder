"""CLAUDE.md file generator."""

from __future__ import annotations

from pathlib import Path

from vacoder.core.scorer import ScanReport


def can_generate(report: ScanReport, repo_path: Path) -> bool:
    """Check if CLAUDE.md generation is applicable."""
    return not (repo_path / "CLAUDE.md").exists()


def _detect_stack(repo_path: Path) -> list[str]:
    """Detect technology stack from project files."""
    stack = []
    indicators = {
        "package.json": "Node.js",
        "tsconfig.json": "TypeScript",
        "pyproject.toml": "Python",
        "Cargo.toml": "Rust",
        "go.mod": "Go",
        "pom.xml": "Java (Maven)",
        "build.gradle": "Java (Gradle)",
        "Gemfile": "Ruby",
        "composer.json": "PHP",
    }
    for filename, tech in indicators.items():
        if (repo_path / filename).exists():
            stack.append(tech)

    # Framework detection from package.json
    pkg = repo_path / "package.json"
    if pkg.exists():
        try:
            content = pkg.read_text(encoding="utf-8")
            frameworks = {
                "next": "Next.js",
                "react": "React",
                "vue": "Vue.js",
                "angular": "Angular",
                "svelte": "Svelte",
                "express": "Express",
                "fastify": "Fastify",
            }
            for key, name in frameworks.items():
                if f'"{key}"' in content:
                    stack.append(name)
        except (PermissionError, UnicodeDecodeError):
            pass

    return stack


def _detect_build_commands(repo_path: Path) -> list[str]:
    """Detect common build/test commands."""
    commands = []
    if (repo_path / "package.json").exists():
        commands.extend(["npm install", "npm run build", "npm test"])
    if (repo_path / "pyproject.toml").exists():
        commands.extend(["pip install -e .", "pytest"])
    if (repo_path / "Makefile").exists():
        commands.append("make")
    if (repo_path / "Cargo.toml").exists():
        commands.extend(["cargo build", "cargo test"])
    if (repo_path / "go.mod").exists():
        commands.extend(["go build ./...", "go test ./..."])
    return commands


def generate(report: ScanReport, repo_path: Path) -> Path:
    """Generate CLAUDE.md file."""
    stack = _detect_stack(repo_path)
    commands = _detect_build_commands(repo_path)

    lines = ["# Project Guidelines\n"]

    # Tech stack
    if stack:
        lines.append("## Tech Stack\n")
        for s in stack:
            lines.append(f"- {s}")
        lines.append("")

    # Build commands
    if commands:
        lines.append("## Build & Test\n")
        lines.append("```bash")
        for cmd in commands:
            lines.append(cmd)
        lines.append("```\n")

    # Code style placeholder
    lines.append("## Code Style\n")
    lines.append("- Follow existing project conventions")
    lines.append("- Use consistent naming patterns")
    lines.append("")

    # Architecture placeholder
    lines.append("## Architecture\n")
    lines.append("<!-- Describe your project architecture here -->\n")

    # Important rules
    lines.append("## Important Rules\n")
    lines.append("IMPORTANT: Always run tests before committing.")
    lines.append("NEVER commit sensitive data (.env, credentials).")
    lines.append("")

    output_path = repo_path / "CLAUDE.md"
    output_path.write_text("\n".join(lines), encoding="utf-8")
    return output_path
