"""Tests for CodeQuality category."""

from __future__ import annotations

from pathlib import Path

from vacoder.categories.code_quality import CodeQualityCategory


def _results_dict(results):
    return {r.item.id: r.status for r in results}


class TestWellConfigured:
    def setup_method(self):
        self.cat = CodeQualityCategory()

    def test_all_items_pass(self, well_configured: Path):
        results = self.cat.analyze(well_configured)
        d = _results_dict(results)
        assert len(results) == 12
        for item_id, status in d.items():
            assert status == "PASS", f"{item_id} should PASS"


class TestBareRepo:
    def setup_method(self):
        self.cat = CodeQualityCategory()

    def test_all_items_fail(self, bare_repo: Path):
        results = self.cat.analyze(bare_repo)
        d = _results_dict(results)
        for item_id, status in d.items():
            assert status == "FAIL", f"{item_id} should FAIL"


class TestEdgeCases:
    def setup_method(self):
        self.cat = CodeQualityCategory()

    def test_python_project(self, tmp_path: Path):
        """Python project with ruff and pytest."""
        (tmp_path / "pyproject.toml").write_text(
            '[tool.ruff]\nline-length = 100\n\n[tool.pytest.ini_options]\ntestpaths = ["tests"]\n'
        )
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)
        assert d["2.1"] == "PASS"  # ruff = linter
        assert d["2.3"] == "PASS"  # pytest
        assert d["2.9"] == "PASS"  # ruff in pyproject = lint script
        assert d["2.11"] == "PASS"  # ruff config = custom rules

    def test_ci_only(self, tmp_path: Path):
        """Only CI configured."""
        (tmp_path / ".github" / "workflows").mkdir(parents=True)
        (tmp_path / ".github" / "workflows" / "ci.yml").write_text("name: CI")
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)
        assert d["2.4"] == "PASS"
        assert d["2.1"] == "FAIL"
