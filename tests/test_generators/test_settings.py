"""Tests for settings.json generator."""

from __future__ import annotations

import json
from pathlib import Path

from vacoder.core.scanner import scan
from vacoder.generators.settings import can_generate, generate


class TestCanGenerate:
    def test_true_when_missing(self, bare_repo: Path):
        report = scan(bare_repo)
        assert can_generate(report, bare_repo)

    def test_false_when_exists(self, well_configured: Path):
        report = scan(well_configured)
        assert not can_generate(report, well_configured)


class TestGenerate:
    def test_creates_valid_json(self, tmp_path: Path):
        report = scan(tmp_path)
        result = generate(report, tmp_path)

        assert result.exists()
        data = json.loads(result.read_text())
        assert "permissions" in data
        assert "allow" in data["permissions"]
        assert "deny" in data["permissions"]
        assert "allowedTools" in data

    def test_detects_npm_lint_hook(self, tmp_path: Path):
        (tmp_path / "package.json").write_text('{"scripts":{"lint":"eslint ."}}')
        report = scan(tmp_path)
        result = generate(report, tmp_path)

        data = json.loads(result.read_text())
        assert "hooks" in data
        assert "PostToolUse" in data["hooks"]

    def test_detects_ruff_hook(self, tmp_path: Path):
        (tmp_path / "pyproject.toml").write_text('[tool.ruff]\nline-length = 100\n')
        report = scan(tmp_path)
        result = generate(report, tmp_path)

        data = json.loads(result.read_text())
        assert "hooks" in data
        assert "ruff" in str(data["hooks"])
