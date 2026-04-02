"""Tests for Documentation category."""

from __future__ import annotations

from pathlib import Path

from vacoder.categories.documentation import DocumentationCategory


def _results_dict(results):
    return {r.item.id: r.status for r in results}


class TestWellConfigured:
    def setup_method(self):
        self.cat = DocumentationCategory()

    def test_all_items_pass(self, well_configured: Path):
        results = self.cat.analyze(well_configured)
        d = _results_dict(results)
        assert len(results) == 8
        for item_id, status in d.items():
            assert status == "PASS", f"{item_id} should PASS"


class TestBareRepo:
    def setup_method(self):
        self.cat = DocumentationCategory()

    def test_mostly_fail(self, bare_repo: Path):
        results = self.cat.analyze(bare_repo)
        d = _results_dict(results)
        assert d["5.1"] == "FAIL"
        assert d["5.8"] == "NA"  # depends on README


class TestEdgeCases:
    def setup_method(self):
        self.cat = DocumentationCategory()

    def test_readme_without_install(self, tmp_path: Path):
        """README exists but lacks install/usage info."""
        (tmp_path / "README.md").write_text("# My Project\n\nA project.\n")
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)
        assert d["5.1"] == "PASS"
        assert d["5.8"] == "FAIL"

    def test_readme_with_install(self, tmp_path: Path):
        """README with install section."""
        (tmp_path / "README.md").write_text("# My Project\n\n## Installation\n\nnpm install\n")
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)
        assert d["5.8"] == "PASS"
