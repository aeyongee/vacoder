"""LLM-based coaching via Claude API."""

from __future__ import annotations

import os
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from vacoder.core.scorer import ScanReport

SYSTEM_PROMPT = """\
당신은 바이브 코딩 전문 코치입니다. 사용자의 레포지토리 분석 결과를 바탕으로 \
AI 에이전트(Claude Code)를 더 효과적으로 활용할 수 있도록 구체적이고 실행 가능한 조언을 제공합니다.

규칙:
- 한국어로 답변하세요.
- 분석 결과에서 FAIL인 항목을 우선적으로 다루세요.
- 각 조언은 구체적인 코드/설정 예시를 포함하세요.
- 사용자의 기술 스택에 맞게 조언을 커스터마이즈하세요.
- 한 번에 3개 이하의 개선사항에 집중하세요."""


def is_available() -> bool:
    """Check if Claude API is available."""
    return bool(os.environ.get("ANTHROPIC_API_KEY"))


def _build_context(report: ScanReport, user_info: dict[str, str] | None = None) -> str:
    """Build context message from scan report."""
    lines = ["## 레포지토리 분석 결과\n"]

    for cs in report.categories:
        lines.append(f"### {cs.name}: {cs.score}점")
        lines.append(f"통과: {cs.passed}, 미통과: {cs.failed}, 해당없음: {cs.na}\n")

    lines.append(f"\n**전체 점수: {report.overall_score}점**\n")

    # Failed items
    failed = [r for r in report.results if r.status == "FAIL"]
    if failed:
        lines.append("\n## 미통과 항목")
        for r in failed:
            detail = f" — {r.detail}" if r.detail else ""
            lines.append(f"- [{r.item.id}] {r.item.name}{detail}")

    if user_info:
        lines.append("\n## 사용자 정보")
        for k, v in user_info.items():
            lines.append(f"- {k}: {v}")

    return "\n".join(lines)


class LLMCoach:
    """Interactive coaching session via Claude API."""

    def __init__(self, report: ScanReport, user_info: dict[str, str] | None = None):
        self.report = report
        self.user_info = user_info
        self.messages: list[dict[str, str]] = []
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                from anthropic import Anthropic
                self._client = Anthropic()
            except ImportError:
                raise RuntimeError(
                    "anthropic 패키지가 설치되지 않았습니다. "
                    "`pip install vacoder[llm]`으로 설치하세요."
                )
        return self._client

    def start(self) -> str:
        """Start coaching session with initial analysis."""
        context = _build_context(self.report, self.user_info)
        self.messages = [
            {"role": "user", "content": f"다음은 내 레포지토리 분석 결과입니다. 가장 중요한 개선사항부터 코칭해주세요.\n\n{context}"},
        ]

        client = self._get_client()
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=self.messages,
        )

        assistant_msg = response.content[0].text
        self.messages.append({"role": "assistant", "content": assistant_msg})
        return assistant_msg

    def chat(self, user_message: str) -> str:
        """Continue coaching conversation."""
        self.messages.append({"role": "user", "content": user_message})

        client = self._get_client()
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2048,
            system=SYSTEM_PROMPT,
            messages=self.messages,
        )

        assistant_msg = response.content[0].text
        self.messages.append({"role": "assistant", "content": assistant_msg})
        return assistant_msg
