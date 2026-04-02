"""Tests for rule-based coaching."""

from __future__ import annotations

from pathlib import Path

from vacoder.coach.rule_coach import get_coaching_for_item, get_failed_coaching
from vacoder.categories.project_context import ProjectContextCategory


class TestRuleCoach:
    def test_known_item_has_template(self):
        coaching = get_coaching_for_item("1.1")
        assert coaching["title"] == "CLAUDE.md 생성하기"
        assert "CLAUDE.md" in coaching["guide"]

    def test_unknown_item_has_default(self):
        coaching = get_coaching_for_item("99.99")
        assert coaching["title"] == "설정 추가"

    def test_failed_coaching_from_bare_repo(self, bare_repo: Path):
        cat = ProjectContextCategory()
        results = cat.analyze(bare_repo)
        guides = get_failed_coaching(results)
        # bare_repo has 3 FAIL items (1.1, 1.9, 1.10)
        assert len(guides) == 3
        assert guides[0]["id"] == "1.1"

    def test_no_coaching_for_all_pass(self, well_configured: Path):
        cat = ProjectContextCategory()
        results = cat.analyze(well_configured)
        guides = get_failed_coaching(results)
        assert len(guides) == 0
