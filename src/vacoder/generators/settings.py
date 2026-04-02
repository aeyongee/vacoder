"""Claude Code settings.json generator."""

from __future__ import annotations

import json
from pathlib import Path

from vacoder.core.scorer import ScanReport


def can_generate(report: ScanReport, repo_path: Path) -> bool:
    """Check if settings.json generation is applicable."""
    return not (repo_path / ".claude" / "settings.json").exists()


def generate(report: ScanReport, repo_path: Path) -> Path:
    """Generate .claude/settings.json with recommended defaults."""
    claude_dir = repo_path / ".claude"
    claude_dir.mkdir(exist_ok=True)

    settings = {
        "permissions": {
            "allow": [
                "Read",
                "Write",
                "Edit",
                "Glob",
                "Grep",
            ],
            "deny": [
                "Bash(rm -rf *)",
                "Bash(git push --force*)",
            ],
        },
        "allowedTools": [
            "Read",
            "Write",
            "Edit",
            "Bash",
            "Glob",
            "Grep",
        ],
    }

    # Add lint/test hooks if detected
    hooks = _detect_hooks(repo_path)
    if hooks:
        settings["hooks"] = hooks

    output_path = claude_dir / "settings.json"
    output_path.write_text(
        json.dumps(settings, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    return output_path


def _detect_hooks(repo_path: Path) -> dict | None:
    """Detect appropriate hooks based on project setup."""
    hooks: dict = {}

    # PostToolUse lint hook
    lint_cmd = None
    if (repo_path / "package.json").exists():
        try:
            content = (repo_path / "package.json").read_text(encoding="utf-8")
            if '"lint"' in content:
                lint_cmd = "npm run lint --silent"
        except (PermissionError, UnicodeDecodeError):
            pass

    if lint_cmd is None:
        if (repo_path / "pyproject.toml").exists():
            try:
                content = (repo_path / "pyproject.toml").read_text(encoding="utf-8")
                if "ruff" in content:
                    lint_cmd = "ruff check --quiet"
            except (PermissionError, UnicodeDecodeError):
                pass

    if lint_cmd:
        hooks["PostToolUse"] = [{"command": lint_cmd}]

    return hooks if hooks else None
