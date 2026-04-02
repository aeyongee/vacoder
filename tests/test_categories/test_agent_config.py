"""Tests for AgentConfig category."""

from __future__ import annotations

import json
from pathlib import Path

from vacoder.categories.agent_config import AgentConfigCategory


def _results_dict(results):
    return {r.item.id: r.status for r in results}


class TestWellConfigured:
    def setup_method(self):
        self.cat = AgentConfigCategory()

    def test_all_items_pass(self, well_configured: Path):
        results = self.cat.analyze(well_configured)
        d = _results_dict(results)
        assert len(results) == 11
        for item_id, status in d.items():
            assert status == "PASS", f"{item_id} should PASS"


class TestBareRepo:
    def setup_method(self):
        self.cat = AgentConfigCategory()

    def test_no_settings(self, bare_repo: Path):
        results = self.cat.analyze(bare_repo)
        d = _results_dict(results)
        assert d["3.1"] == "FAIL"
        # Items dependent on settings.json should be NA
        for item_id in ["3.2", "3.8", "3.9", "3.10", "3.11"]:
            assert d[item_id] == "NA", f"{item_id} should be NA"


class TestEdgeCases:
    def setup_method(self):
        self.cat = AgentConfigCategory()

    def test_minimal_settings(self, tmp_path: Path):
        """Only settings.json with no specific keys."""
        claude_dir = tmp_path / ".claude"
        claude_dir.mkdir()
        (claude_dir / "settings.json").write_text(json.dumps({"version": 1}))
        results = self.cat.analyze(tmp_path)
        d = _results_dict(results)
        assert d["3.1"] == "PASS"
        assert d["3.2"] == "FAIL"  # no permissions
        assert d["3.8"] == "FAIL"  # no allowedTools
