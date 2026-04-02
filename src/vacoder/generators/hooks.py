"""Claude Code hooks generator."""

from __future__ import annotations

from pathlib import Path

from vacoder.core.scorer import ScanReport


def can_generate(report: ScanReport, repo_path: Path) -> bool:
    """Check if hooks generation is applicable."""
    hooks_dir = repo_path / ".claude" / "hooks"
    if hooks_dir.is_dir() and any(hooks_dir.iterdir()):
        return False
    return True


def generate(report: ScanReport, repo_path: Path) -> Path:
    """Generate .claude/hooks/ with useful default scripts."""
    hooks_dir = repo_path / ".claude" / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)

    # Pre-commit style hook
    pre_tool = hooks_dir / "pre-tool-use.sh"
    pre_tool.write_text(
        "#!/bin/bash\n"
        "# Pre-tool-use hook: validate before destructive operations\n"
        "# This hook runs before Claude executes any tool\n\n"
        'TOOL_NAME="${1:-}"\n\n'
        "# Block dangerous commands\n"
        'if [[ "$TOOL_NAME" == "Bash" ]]; then\n'
        '  COMMAND="${2:-}"\n'
        '  if echo "$COMMAND" | grep -qE "rm\\s+-rf\\s+/|drop\\s+database|DROP\\s+TABLE"; then\n'
        '    echo "BLOCKED: Dangerous command detected"\n'
        "    exit 1\n"
        "  fi\n"
        "fi\n",
        encoding="utf-8",
    )
    pre_tool.chmod(0o755)

    # Post-edit lint hook
    test_cmd = _detect_test_command(repo_path)
    if test_cmd:
        post_tool = hooks_dir / "post-tool-use.sh"
        post_tool.write_text(
            "#!/bin/bash\n"
            "# Post-tool-use hook: run tests after file modifications\n\n"
            'TOOL_NAME="${1:-}"\n\n'
            'if [[ "$TOOL_NAME" == "Write" || "$TOOL_NAME" == "Edit" ]]; then\n'
            f"  {test_cmd} 2>/dev/null\n"
            "fi\n",
            encoding="utf-8",
        )
        post_tool.chmod(0o755)

    return hooks_dir


def _detect_test_command(repo_path: Path) -> str | None:
    """Detect appropriate test command."""
    if (repo_path / "package.json").exists():
        return "npm test --silent"
    if (repo_path / "pyproject.toml").exists():
        return "pytest -x --quiet"
    if (repo_path / "Cargo.toml").exists():
        return "cargo test --quiet"
    if (repo_path / "go.mod").exists():
        return "go test ./..."
    return None
