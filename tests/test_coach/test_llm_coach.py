"""Tests for LLM coaching (mock-based)."""

from __future__ import annotations

from unittest.mock import MagicMock, patch

from vacoder.coach.llm_coach import LLMCoach, _build_context, is_available
from vacoder.core.scorer import CategoryScore, ScanReport
from vacoder.core.checklist import ChecklistItem, ChecklistResult


def _make_report() -> ScanReport:
    item = ChecklistItem("1.1", "CLAUDE.md 존재", "test", "A", "프로젝트 컨텍스트")
    result = ChecklistResult(item, "FAIL", "CLAUDE.md 없음")
    cs = CategoryScore(name="프로젝트 컨텍스트", score=0.0, passed=0, failed=1, na=0, total=1)
    return ScanReport(categories=[cs], overall_score=0.0, results=[result])


class TestBuildContext:
    def test_includes_score(self):
        report = _make_report()
        ctx = _build_context(report)
        assert "0.0점" in ctx

    def test_includes_failed_items(self):
        report = _make_report()
        ctx = _build_context(report)
        assert "CLAUDE.md 존재" in ctx

    def test_includes_user_info(self):
        report = _make_report()
        ctx = _build_context(report, {"목표": "코드 리뷰"})
        assert "코드 리뷰" in ctx


class TestIsAvailable:
    def test_not_available_without_key(self):
        with patch.dict("os.environ", {}, clear=True):
            assert not is_available()

    def test_available_with_key(self):
        with patch.dict("os.environ", {"ANTHROPIC_API_KEY": "test-key"}):
            assert is_available()


class TestLLMCoach:
    def test_start_calls_api(self):
        report = _make_report()
        coach = LLMCoach(report)

        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="CLAUDE.md를 생성하세요.")]
        mock_client.messages.create.return_value = mock_response
        coach._client = mock_client

        result = coach.start()
        assert "CLAUDE.md" in result
        mock_client.messages.create.assert_called_once()

    def test_chat_appends_messages(self):
        report = _make_report()
        coach = LLMCoach(report)
        coach.messages = [
            {"role": "user", "content": "test"},
            {"role": "assistant", "content": "response"},
        ]

        mock_client = MagicMock()
        mock_response = MagicMock()
        mock_response.content = [MagicMock(text="추가 조언입니다.")]
        mock_client.messages.create.return_value = mock_response
        coach._client = mock_client

        result = coach.chat("더 알려줘")
        assert len(coach.messages) == 4
        assert result == "추가 조언입니다."
