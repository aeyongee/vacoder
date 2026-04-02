"""Rule-based coaching fallback (no LLM required)."""

from __future__ import annotations

from vacoder.core.checklist import ChecklistResult

# Category-specific coaching templates
COACHING_TEMPLATES: dict[str, dict[str, str]] = {
    "1.1": {
        "title": "CLAUDE.md 생성하기",
        "guide": (
            "프로젝트 루트에 CLAUDE.md를 생성하세요.\n"
            "이 파일은 AI 에이전트가 프로젝트를 이해하는 핵심 컨텍스트입니다.\n\n"
            "포함할 내용:\n"
            "- 프로젝트 개요 및 기술 스택\n"
            "- 빌드/테스트 명령\n"
            "- 코드 스타일 가이드\n"
            "- 아키텍처 설명\n"
            "- 환경변수 목록"
        ),
    },
    "1.2": {
        "title": "CLAUDE.md 간결하게 유지",
        "guide": (
            "CLAUDE.md는 200줄 이하로 유지하세요.\n"
            "AI 에이전트의 컨텍스트 윈도우를 효율적으로 사용하려면 핵심만 담아야 합니다.\n"
            "상세 문서는 별도 파일로 분리하고 CLAUDE.md에서 참조하세요."
        ),
    },
    "1.3": {
        "title": "마크다운 구조화",
        "guide": (
            "CLAUDE.md를 `#` 헤더와 `-` 리스트로 구조화하세요.\n"
            "AI가 섹션을 빠르게 파싱할 수 있습니다."
        ),
    },
    "1.4": {
        "title": "빌드/테스트 명령 추가",
        "guide": (
            "CLAUDE.md에 빌드/테스트 명령을 추가하세요:\n"
            "```\n## Build & Test\n```bash\nnpm run build\nnpm test\n```\n```"
        ),
    },
    "1.5": {
        "title": "코드 스타일 가이드 추가",
        "guide": "CLAUDE.md에 코딩 컨벤션을 명시하세요 (네이밍, 들여쓰기, 포매터 등).",
    },
    "1.6": {
        "title": "아키텍처 설명 추가",
        "guide": "CLAUDE.md에 프로젝트 구조와 아키텍처 패턴을 설명하세요.",
    },
    "1.7": {
        "title": "환경변수 문서화",
        "guide": "CLAUDE.md에 필수 환경변수 목록과 설명을 추가하세요.",
    },
    "1.8": {
        "title": "서브디렉토리 CLAUDE.md",
        "guide": "모노레포의 각 패키지에 CLAUDE.md를 추가하세요.",
    },
    "1.9": {
        "title": ".claudeignore 생성",
        "guide": (
            ".claudeignore 파일로 AI가 무시할 파일/디렉토리를 지정하세요.\n"
            "예: node_modules/, dist/, .env, *.lock"
        ),
    },
    "1.10": {
        "title": "AGENTS.md 생성",
        "guide": "AGENTS.md로 에이전트별 역할과 가이드라인을 정의하세요.",
    },
    "1.11": {
        "title": "강조 표현 활용",
        "guide": (
            "중요한 규칙에 IMPORTANT, NEVER, ALWAYS 등 강조 표현을 사용하세요.\n"
            "AI가 이 키워드를 우선순위 높게 처리합니다."
        ),
    },
    "1.12": {
        "title": "기술 스택 명시",
        "guide": "CLAUDE.md에 사용 중인 기술 스택을 명시하세요 (React, Python, PostgreSQL 등).",
    },
    "2.1": {
        "title": "린터 설정",
        "guide": "ESLint, Ruff, Flake8 등 린터를 설정하세요. AI가 코드를 작성할 때 린터 규칙을 준수합니다.",
    },
    "2.2": {
        "title": "포매터 설정",
        "guide": "Prettier, Black 등 포매터를 설정하세요.",
    },
    "2.3": {
        "title": "테스트 프레임워크 설정",
        "guide": "pytest, Jest 등 테스트 프레임워크를 설정하세요.",
    },
    "2.4": {
        "title": "CI/CD 파이프라인",
        "guide": "GitHub Actions 등 CI를 설정하여 자동 검증을 활성화하세요.",
    },
    "2.5": {
        "title": "pre-commit 훅",
        "guide": "pre-commit이나 husky로 커밋 전 자동 검증을 추가하세요.",
    },
    "2.6": {
        "title": "타입 체크 설정",
        "guide": "TypeScript, mypy 등 타입 체크를 설정하세요.",
    },
    "2.7": {
        "title": ".editorconfig 추가",
        "guide": ".editorconfig로 에디터 간 일관된 설정을 유지하세요.",
    },
    "3.1": {
        "title": "settings.json 생성",
        "guide": (
            ".claude/settings.json을 생성하여 Claude Code 동작을 커스터마이즈하세요.\n"
            "permissions, hooks, allowedTools 등을 설정할 수 있습니다."
        ),
    },
    "3.3": {
        "title": "hooks 설정",
        "guide": "Claude Code hooks로 도구 실행 전후에 자동 검증을 추가하세요.",
    },
    "3.5": {
        "title": "MCP 서버 설정",
        "guide": ".claude/mcp.json으로 MCP 서버를 연결하여 외부 도구를 활용하세요.",
    },
    "4.1": {
        "title": ".gitignore 생성",
        "guide": ".gitignore로 추적 불필요한 파일을 제외하세요.",
    },
    "5.1": {
        "title": "README.md 생성",
        "guide": "README.md에 프로젝트 설명, 설치법, 사용법을 작성하세요.",
    },
}

# Default template for items not in the map
DEFAULT_TEMPLATE = {
    "title": "설정 추가",
    "guide": "해당 항목을 설정하여 바이브 코딩 환경을 개선하세요.",
}


def get_coaching_for_item(item_id: str) -> dict[str, str]:
    """Get coaching template for a specific checklist item."""
    return COACHING_TEMPLATES.get(item_id, DEFAULT_TEMPLATE)


def get_failed_coaching(results: list[ChecklistResult]) -> list[dict[str, str]]:
    """Get coaching guides for all failed items, sorted by priority (category order)."""
    guides = []
    for r in results:
        if r.status == "FAIL":
            template = get_coaching_for_item(r.item.id)
            guides.append({
                "id": r.item.id,
                "name": r.item.name,
                "title": template["title"],
                "guide": template["guide"],
                "detail": r.detail or "",
            })
    return guides
