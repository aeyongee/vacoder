"""Tests for CLAUDE.md generator."""

from __future__ import annotations

from pathlib import Path

from vacoder.core.scanner import scan
from vacoder.generators.claude_md import can_generate, generate


class TestCanGenerate:
    def test_true_when_missing(self, bare_repo: Path):
        report = scan(bare_repo)
        assert can_generate(report, bare_repo)

    def test_false_when_exists(self, well_configured: Path):
        report = scan(well_configured)
        assert not can_generate(report, well_configured)


class TestGenerate:
    def test_creates_file(self, tmp_path: Path):
        (tmp_path / "package.json").write_text('{"name":"test","dependencies":{"react":"^18"}}')
        (tmp_path / "tsconfig.json").write_text('{}')
        report = scan(tmp_path)
        result = generate(report, tmp_path)

        assert result.exists()
        content = result.read_text()
        assert "# Project Guidelines" in content
        assert "Node.js" in content
        assert "TypeScript" in content
        assert "npm" in content

    def test_python_project(self, tmp_path: Path):
        (tmp_path / "pyproject.toml").write_text('[project]\nname = "test"\n')
        report = scan(tmp_path)
        result = generate(report, tmp_path)

        content = result.read_text()
        assert "Python" in content
        assert "pytest" in content

    def test_does_not_overwrite(self, tmp_path: Path):
        (tmp_path / "CLAUDE.md").write_text("existing content")
        report = scan(tmp_path)
        assert not can_generate(report, tmp_path)
