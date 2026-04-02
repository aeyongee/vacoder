"""Tests for RepoStructure category."""

from __future__ import annotations

from pathlib import Path

from vacoder.categories.repo_structure import RepoStructureCategory


def _results_dict(results):
    return {r.item.id: r.status for r in results}


class TestWellConfigured:
    def setup_method(self):
        self.cat = RepoStructureCategory()

    def test_all_applicable_pass(self, well_configured: Path):
        results = self.cat.analyze(well_configured)
        d = _results_dict(results)
        assert len(results) == 8
        for item_id, status in d.items():
            assert status in ("PASS", "NA"), f"{item_id} is {status}"


class TestBareRepo:
    def setup_method(self):
        self.cat = RepoStructureCategory()

    def test_mostly_fail(self, bare_repo: Path):
        results = self.cat.analyze(bare_repo)
        d = _results_dict(results)
        assert d["4.1"] == "FAIL"
        assert d["4.3"] == "FAIL"
        assert d["4.6"] == "FAIL"


class TestEdgeCases:
    def setup_method(self):
        self.cat = RepoStructureCategory()

    def test_mixed_naming(self, tmp_path: Path):
        """Directories with mixed naming conventions."""
        (tmp_path / "myModule").mkdir()
        (tmp_path / "my_module").mkdir()
        (tmp_path / "my-module").mkdir()
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)
        assert d["4.4"] == "FAIL"
