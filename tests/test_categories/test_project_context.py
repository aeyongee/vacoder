"""Tests for ProjectContext category."""

from __future__ import annotations

from pathlib import Path

from vacoder.categories.project_context import ProjectContextCategory


def _results_dict(results):
    return {r.item.id: r.status for r in results}


class TestWellConfigured:
    def setup_method(self):
        self.cat = ProjectContextCategory()

    def test_all_applicable_items_pass(self, well_configured: Path):
        results = self.cat.analyze(well_configured)
        d = _results_dict(results)

        assert d["1.1"] == "PASS"  # CLAUDE.md exists
        assert d["1.2"] == "PASS"  # <= 200 lines
        assert d["1.3"] == "PASS"  # markdown structure
        assert d["1.4"] == "PASS"  # build/test commands
        assert d["1.5"] == "PASS"  # code style
        assert d["1.6"] == "PASS"  # architecture
        assert d["1.7"] == "PASS"  # env vars
        assert d["1.8"] == "NA"  # not monorepo
        assert d["1.9"] == "PASS"  # .claudeignore
        assert d["1.10"] == "PASS"  # AGENTS.md
        assert d["1.11"] == "PASS"  # emphasis
        assert d["1.12"] == "PASS"  # tech stack

    def test_result_count(self, well_configured: Path):
        results = self.cat.analyze(well_configured)
        assert len(results) == 12


class TestBareRepo:
    def setup_method(self):
        self.cat = ProjectContextCategory()

    def test_all_items_fail(self, bare_repo: Path):
        results = self.cat.analyze(bare_repo)
        d = _results_dict(results)

        assert d["1.1"] == "FAIL"
        # 1.2-1.7, 1.11, 1.12 should be NA (depends on CLAUDE.md)
        for item_id in ["1.2", "1.3", "1.4", "1.5", "1.6", "1.7", "1.11", "1.12"]:
            assert d[item_id] == "NA", f"{item_id} should be NA when CLAUDE.md missing"
        assert d["1.8"] == "NA"  # not monorepo
        assert d["1.9"] == "FAIL"
        assert d["1.10"] == "FAIL"


class TestEdgeCases:
    def setup_method(self):
        self.cat = ProjectContextCategory()

    def test_minimal_claude_md(self, tmp_path: Path):
        """Minimal CLAUDE.md with no structure."""
        (tmp_path / "CLAUDE.md").write_text("Just a single line.")
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)

        assert d["1.1"] == "PASS"
        assert d["1.2"] == "PASS"  # 1 line < 200
        assert d["1.3"] == "FAIL"  # no headers/lists
        assert d["1.4"] == "FAIL"  # no build commands
        assert d["1.11"] == "FAIL"  # no emphasis

    def test_long_claude_md(self, tmp_path: Path):
        """CLAUDE.md over 200 lines."""
        lines = ["# Header\n"] + ["- item\n"] * 201
        (tmp_path / "CLAUDE.md").write_text("".join(lines))
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)

        assert d["1.2"] == "FAIL"

    def test_monorepo_detection(self, tmp_path: Path):
        """Monorepo with sub-packages but no sub CLAUDE.md."""
        (tmp_path / "CLAUDE.md").write_text("# Root")
        (tmp_path / "pkg-a").mkdir()
        (tmp_path / "pkg-a" / "package.json").write_text("{}")
        (tmp_path / "pkg-b").mkdir()
        (tmp_path / "pkg-b" / "package.json").write_text("{}")
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)

        assert d["1.8"] == "FAIL"  # monorepo detected but no sub CLAUDE.md

    def test_monorepo_with_sub_claude_md(self, tmp_path: Path):
        """Monorepo with sub CLAUDE.md."""
        (tmp_path / "CLAUDE.md").write_text("# Root")
        (tmp_path / "pkg-a").mkdir()
        (tmp_path / "pkg-a" / "package.json").write_text("{}")
        (tmp_path / "pkg-a" / "CLAUDE.md").write_text("# Pkg A")
        (tmp_path / "pkg-b").mkdir()
        (tmp_path / "pkg-b" / "package.json").write_text("{}")
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)

        assert d["1.8"] == "PASS"
