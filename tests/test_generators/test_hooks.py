"""Tests for hooks generator."""

from __future__ import annotations

import os
from pathlib import Path

from vacoder.core.scanner import scan
from vacoder.generators.hooks import can_generate, generate


class TestCanGenerate:
    def test_true_when_missing(self, bare_repo: Path):
        report = scan(bare_repo)
        assert can_generate(report, bare_repo)

    def test_false_when_exists(self, well_configured: Path):
        report = scan(well_configured)
        assert not can_generate(report, well_configured)


class TestGenerate:
    def test_creates_hooks_dir(self, tmp_path: Path):
        report = scan(tmp_path)
        result = generate(report, tmp_path)

        assert result.is_dir()
        assert (result / "pre-tool-use.sh").exists()

    def test_pre_tool_is_executable(self, tmp_path: Path):
        report = scan(tmp_path)
        result = generate(report, tmp_path)

        pre_tool = result / "pre-tool-use.sh"
        assert os.access(pre_tool, os.X_OK)

    def test_post_tool_for_node_project(self, tmp_path: Path):
        (tmp_path / "package.json").write_text('{}')
        report = scan(tmp_path)
        result = generate(report, tmp_path)

        post_tool = result / "post-tool-use.sh"
        assert post_tool.exists()
        assert "npm test" in post_tool.read_text()

    def test_post_tool_for_python_project(self, tmp_path: Path):
        (tmp_path / "pyproject.toml").write_text('[project]\nname = "test"\n')
        report = scan(tmp_path)
        result = generate(report, tmp_path)

        post_tool = result / "post-tool-use.sh"
        assert post_tool.exists()
        assert "pytest" in post_tool.read_text()
