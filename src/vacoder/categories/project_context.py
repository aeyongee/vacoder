"""Project Context category - 12 checklist items for CLAUDE.md and project context."""

from __future__ import annotations

import re
from pathlib import Path

from vacoder.categories.base import BaseCategory
from vacoder.core.checklist import ChecklistItem, ChecklistResult

CATEGORY = "프로젝트 컨텍스트"

ITEMS = [
    ChecklistItem("1.1", "CLAUDE.md 존재", "프로젝트 루트에 CLAUDE.md 파일이 존재하는가", "A", CATEGORY),
    ChecklistItem("1.2", "CLAUDE.md 적정 길이", "CLAUDE.md가 200줄 이하로 간결한가", "B", CATEGORY),
    ChecklistItem("1.3", "마크다운 구조화", "CLAUDE.md가 헤더와 리스트로 구조화되어 있는가", "B", CATEGORY),
    ChecklistItem("1.4", "빌드/테스트 명령 포함", "빌드 및 테스트 실행 명령이 문서화되어 있는가", "B", CATEGORY),
    ChecklistItem("1.5", "코드 스타일 가이드", "코딩 스타일/컨벤션이 명시되어 있는가", "B", CATEGORY),
    ChecklistItem("1.6", "아키텍처 기술", "프로젝트 아키텍처/설계가 설명되어 있는가", "B", CATEGORY),
    ChecklistItem("1.7", "환경변수 문서화", "환경변수 정보가 문서화되어 있는가", "B", CATEGORY),
    ChecklistItem("1.8", "서브디렉토리 CLAUDE.md", "모노레포 시 서브디렉토리에도 CLAUDE.md가 존재하는가", "A", CATEGORY),
    ChecklistItem("1.9", ".claudeignore 존재", ".claudeignore 파일이 존재하는가", "A", CATEGORY),
    ChecklistItem("1.10", "AGENTS.md 존재", "AGENTS.md 파일이 존재하는가", "A", CATEGORY),
    ChecklistItem("1.11", "강조 표현 활용", "CLAUDE.md에 IMPORTANT/NEVER/ALWAYS 등 강조 표현이 있는가", "B", CATEGORY),
    ChecklistItem("1.12", "프로젝트 스택 명시", "사용 기술 스택이 CLAUDE.md에 명시되어 있는가", "B", CATEGORY),
]

# Patterns for Tier B detection
BUILD_TEST_PATTERNS = re.compile(
    r"(?:npm\s+run|yarn|pnpm|pytest|python\s+-m\s+pytest|make\b|cargo\s+(?:build|test)|"
    r"go\s+(?:build|test)|gradle|mvn|dotnet\s+(?:build|test)|bundle\s+exec|rake|"
    r"pip\s+install|poetry\s+install)",
    re.IGNORECASE,
)

STYLE_PATTERNS = re.compile(
    r"(?:style|convention|naming|indent|tab|space|format|lint|스타일|컨벤션|네이밍)",
    re.IGNORECASE,
)

ARCHITECTURE_PATTERNS = re.compile(
    r"(?:architect|아키텍처|설계|design|pattern|구조|structure|layer|모듈|module)",
    re.IGNORECASE,
)

ENV_PATTERNS = re.compile(
    r"(?:env|환경변수|environment|API_KEY|SECRET|\.env|config)",
    re.IGNORECASE,
)

EMPHASIS_PATTERNS = re.compile(
    r"(?:IMPORTANT|YOU\s+MUST|NEVER|ALWAYS|CRITICAL|DO\s+NOT|MUST\s+NOT|반드시|절대)",
)

STACK_PATTERNS = re.compile(
    r"(?:React|Next\.?js|Vue|Angular|Svelte|Django|Flask|FastAPI|Spring|Express|"
    r"TypeScript|Python|Java|Rust|Go|Ruby|Node\.?js|PostgreSQL|MySQL|MongoDB|Redis|"
    r"Docker|Kubernetes|AWS|GCP|Azure|Tailwind|GraphQL)",
    re.IGNORECASE,
)


def _read_file(path: Path) -> str | None:
    """Read file contents, return None if not found."""
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, PermissionError, UnicodeDecodeError):
        return None


def _has_markdown_structure(content: str) -> bool:
    """Check if content uses headers and lists."""
    has_headers = bool(re.search(r"^#{1,3}\s+\S", content, re.MULTILINE))
    has_lists = bool(re.search(r"^[\s]*[-*]\s+\S", content, re.MULTILINE))
    return has_headers and has_lists


def _is_monorepo(repo_path: Path) -> bool:
    """Heuristic: monorepo if multiple package.json/pyproject.toml or known markers."""
    indicators = list(repo_path.glob("*/package.json")) + list(
        repo_path.glob("*/pyproject.toml")
    )
    has_workspaces = (repo_path / "pnpm-workspace.yaml").exists()
    has_lerna = (repo_path / "lerna.json").exists()
    return len(indicators) >= 2 or has_workspaces or has_lerna


class ProjectContextCategory(BaseCategory):
    """Analyzes project context configuration (CLAUDE.md, etc.)."""

    name = CATEGORY
    description = "CLAUDE.md 및 프로젝트 컨텍스트 설정 상태를 분석합니다."
    weight = 1.0

    def analyze(self, repo_path: Path) -> list[ChecklistResult]:
        results: list[ChecklistResult] = []
        claude_md = repo_path / "CLAUDE.md"
        content = _read_file(claude_md)

        # 1.1 CLAUDE.md 존재 (Tier A)
        if content is not None:
            results.append(ChecklistResult(ITEMS[0], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[0], "FAIL", "CLAUDE.md 파일이 없습니다"))

        # 1.2 적정 길이 (Tier B) - depends on 1.1
        if content is None:
            results.append(ChecklistResult(ITEMS[1], "NA", "CLAUDE.md 없음"))
        elif len(content.splitlines()) <= 200:
            results.append(ChecklistResult(ITEMS[1], "PASS"))
        else:
            line_count = len(content.splitlines())
            results.append(
                ChecklistResult(ITEMS[1], "FAIL", f"CLAUDE.md가 {line_count}줄입니다 (권장: 200줄 이하)")
            )

        # 1.3 마크다운 구조화 (Tier B)
        if content is None:
            results.append(ChecklistResult(ITEMS[2], "NA", "CLAUDE.md 없음"))
        elif _has_markdown_structure(content):
            results.append(ChecklistResult(ITEMS[2], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[2], "FAIL", "헤더(#)와 리스트(-/*)를 사용하세요"))

        # 1.4 빌드/테스트 명령 (Tier B)
        if content is None:
            results.append(ChecklistResult(ITEMS[3], "NA", "CLAUDE.md 없음"))
        elif BUILD_TEST_PATTERNS.search(content):
            results.append(ChecklistResult(ITEMS[3], "PASS"))
        else:
            results.append(
                ChecklistResult(ITEMS[3], "FAIL", "빌드/테스트 명령이 CLAUDE.md에 없습니다")
            )

        # 1.5 코드 스타일 (Tier B)
        if content is None:
            results.append(ChecklistResult(ITEMS[4], "NA", "CLAUDE.md 없음"))
        elif STYLE_PATTERNS.search(content):
            results.append(ChecklistResult(ITEMS[4], "PASS"))
        else:
            results.append(
                ChecklistResult(ITEMS[4], "FAIL", "코드 스타일/컨벤션 가이드가 없습니다")
            )

        # 1.6 아키텍처 기술 (Tier B)
        if content is None:
            results.append(ChecklistResult(ITEMS[5], "NA", "CLAUDE.md 없음"))
        elif ARCHITECTURE_PATTERNS.search(content):
            results.append(ChecklistResult(ITEMS[5], "PASS"))
        else:
            results.append(
                ChecklistResult(ITEMS[5], "FAIL", "아키텍처/설계 설명이 없습니다")
            )

        # 1.7 환경변수 문서화 (Tier B)
        if content is None:
            results.append(ChecklistResult(ITEMS[6], "NA", "CLAUDE.md 없음"))
        elif ENV_PATTERNS.search(content):
            results.append(ChecklistResult(ITEMS[6], "PASS"))
        else:
            results.append(
                ChecklistResult(ITEMS[6], "FAIL", "환경변수 정보가 없습니다")
            )

        # 1.8 서브디렉토리 CLAUDE.md (Tier A) - NA if not monorepo
        if not _is_monorepo(repo_path):
            results.append(ChecklistResult(ITEMS[7], "NA", "모노레포가 아닙니다"))
        else:
            sub_claude_mds = list(repo_path.glob("*/CLAUDE.md"))
            if sub_claude_mds:
                results.append(ChecklistResult(ITEMS[7], "PASS"))
            else:
                results.append(
                    ChecklistResult(ITEMS[7], "FAIL", "모노레포에 서브디렉토리 CLAUDE.md가 없습니다")
                )

        # 1.9 .claudeignore 존재 (Tier A)
        if (repo_path / ".claudeignore").exists():
            results.append(ChecklistResult(ITEMS[8], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[8], "FAIL", ".claudeignore 파일이 없습니다"))

        # 1.10 AGENTS.md 존재 (Tier A)
        if (repo_path / "AGENTS.md").exists():
            results.append(ChecklistResult(ITEMS[9], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[9], "FAIL", "AGENTS.md 파일이 없습니다"))

        # 1.11 강조 표현 활용 (Tier B)
        if content is None:
            results.append(ChecklistResult(ITEMS[10], "NA", "CLAUDE.md 없음"))
        elif EMPHASIS_PATTERNS.search(content):
            results.append(ChecklistResult(ITEMS[10], "PASS"))
        else:
            results.append(
                ChecklistResult(ITEMS[10], "FAIL", "강조 표현(IMPORTANT, NEVER 등)이 없습니다")
            )

        # 1.12 프로젝트 스택 명시 (Tier B)
        if content is None:
            results.append(ChecklistResult(ITEMS[11], "NA", "CLAUDE.md 없음"))
        elif STACK_PATTERNS.search(content):
            results.append(ChecklistResult(ITEMS[11], "PASS"))
        else:
            results.append(
                ChecklistResult(ITEMS[11], "FAIL", "기술 스택이 CLAUDE.md에 명시되지 않았습니다")
            )

        return results
