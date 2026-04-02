"""Documentation category - 8 checklist items."""

from __future__ import annotations

import re
from pathlib import Path

from vacoder.categories.base import BaseCategory
from vacoder.core.checklist import ChecklistItem, ChecklistResult

CATEGORY = "문서화"

ITEMS = [
    ChecklistItem("5.1", "README.md 존재", "프로젝트 루트에 README.md가 존재하는가", "A", CATEGORY),
    ChecklistItem("5.2", "API 문서", "API 문서(Swagger/OpenAPI/typedoc 등)가 존재하는가", "A", CATEGORY),
    ChecklistItem("5.3", "소스 코드 docstring", "소스 파일에 docstring/JSDoc이 존재하는가", "B", CATEGORY),
    ChecklistItem("5.4", "타입 정의", "TypeScript/Python 타입 힌트 등 타입 정의가 사용되는가", "B", CATEGORY),
    ChecklistItem("5.5", "CHANGELOG 존재", "CHANGELOG.md 또는 릴리스 노트가 존재하는가", "A", CATEGORY),
    ChecklistItem("5.6", "CONTRIBUTING.md 존재", "CONTRIBUTING.md 파일이 존재하는가", "A", CATEGORY),
    ChecklistItem("5.7", "LICENSE 존재", "LICENSE 파일이 존재하는가", "A", CATEGORY),
    ChecklistItem("5.8", "README 충실도", "README에 설치/사용법/설명이 포함되어 있는가", "B", CATEGORY),
]

API_DOC_FILES = [
    "swagger.json", "swagger.yaml", "openapi.json", "openapi.yaml",
    "openapi.yml", "swagger.yml",
]
API_DOC_DIRS = ["docs/api", "docs", "doc"]

DOCSTRING_PATTERNS = {
    "py": re.compile(r'"""[\s\S]*?"""|\'\'\'[\s\S]*?\'\'\''),
    "ts": re.compile(r"/\*\*[\s\S]*?\*/"),
    "js": re.compile(r"/\*\*[\s\S]*?\*/"),
    "java": re.compile(r"/\*\*[\s\S]*?\*/"),
}

TYPE_PATTERNS = {
    "py": re.compile(r"(?:def\s+\w+\(.*:.*\)|->|:\s*(?:int|str|float|bool|list|dict|Optional|Union))"),
    "ts": re.compile(r"(?::\s*(?:string|number|boolean|void|any|Array)|interface\s|type\s)"),
}

README_QUALITY_PATTERNS = re.compile(
    r"(?:install|usage|getting\s+started|설치|사용법|시작하기|how\s+to)",
    re.IGNORECASE,
)


def _read_file(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, PermissionError, UnicodeDecodeError):
        return None


def _sample_files(repo_path: Path, ext: str, max_files: int = 5) -> list[Path]:
    """Sample up to max_files of the given extension, skipping hidden/vendor dirs."""
    found = []
    for f in repo_path.rglob(f"*.{ext}"):
        parts = f.relative_to(repo_path).parts
        if any(p.startswith(".") or p in ("node_modules", "vendor", "__pycache__", "dist", "build") for p in parts):
            continue
        found.append(f)
        if len(found) >= max_files:
            break
    return found


def _check_docstrings(repo_path: Path) -> bool:
    """Check if sampled source files contain docstrings."""
    for ext, pattern in DOCSTRING_PATTERNS.items():
        files = _sample_files(repo_path, ext)
        for f in files:
            content = _read_file(f)
            if content and pattern.search(content):
                return True
    return False


def _check_type_definitions(repo_path: Path) -> bool:
    """Check if source files use type annotations."""
    # TypeScript files are strong indicator
    ts_files = _sample_files(repo_path, "ts") + _sample_files(repo_path, "tsx")
    if ts_files:
        return True

    for ext, pattern in TYPE_PATTERNS.items():
        files = _sample_files(repo_path, ext)
        for f in files:
            content = _read_file(f)
            if content and pattern.search(content):
                return True
    return False


def _check_api_docs(repo_path: Path) -> bool:
    """Check for API documentation files."""
    for f in API_DOC_FILES:
        if (repo_path / f).exists():
            return True
    for d in API_DOC_DIRS:
        dir_path = repo_path / d
        if dir_path.is_dir() and any(dir_path.iterdir()):
            return True
    return False


class DocumentationCategory(BaseCategory):
    """Analyzes project documentation quality."""

    name = CATEGORY
    description = "README, API 문서, docstring, 타입 정의 등 문서화 수준을 분석합니다."
    weight = 1.0

    def analyze(self, repo_path: Path) -> list[ChecklistResult]:
        results: list[ChecklistResult] = []

        # 5.1 README.md
        readme = repo_path / "README.md"
        readme_content = _read_file(readme)
        has_readme = readme_content is not None
        results.append(ChecklistResult(
            ITEMS[0], "PASS" if has_readme else "FAIL",
            None if has_readme else "README.md가 없습니다",
        ))

        # 5.2 API 문서
        has_api = _check_api_docs(repo_path)
        results.append(ChecklistResult(
            ITEMS[1], "PASS" if has_api else "FAIL",
            None if has_api else "API 문서가 없습니다",
        ))

        # 5.3 docstring
        has_docstrings = _check_docstrings(repo_path)
        results.append(ChecklistResult(
            ITEMS[2], "PASS" if has_docstrings else "FAIL",
            None if has_docstrings else "소스 코드에 docstring이 없습니다",
        ))

        # 5.4 타입 정의
        has_types = _check_type_definitions(repo_path)
        results.append(ChecklistResult(
            ITEMS[3], "PASS" if has_types else "FAIL",
            None if has_types else "타입 정의가 사용되지 않습니다",
        ))

        # 5.5 CHANGELOG
        has_changelog = (repo_path / "CHANGELOG.md").exists() or (repo_path / "CHANGELOG").exists()
        results.append(ChecklistResult(
            ITEMS[4], "PASS" if has_changelog else "FAIL",
            None if has_changelog else "CHANGELOG이 없습니다",
        ))

        # 5.6 CONTRIBUTING.md
        has_contributing = (repo_path / "CONTRIBUTING.md").exists()
        results.append(ChecklistResult(
            ITEMS[5], "PASS" if has_contributing else "FAIL",
            None if has_contributing else "CONTRIBUTING.md가 없습니다",
        ))

        # 5.7 LICENSE
        has_license = (repo_path / "LICENSE").exists() or (repo_path / "LICENSE.md").exists()
        results.append(ChecklistResult(
            ITEMS[6], "PASS" if has_license else "FAIL",
            None if has_license else "LICENSE 파일이 없습니다",
        ))

        # 5.8 README 충실도
        if readme_content is None:
            results.append(ChecklistResult(ITEMS[7], "NA", "README.md 없음"))
        elif README_QUALITY_PATTERNS.search(readme_content):
            results.append(ChecklistResult(ITEMS[7], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[7], "FAIL", "README에 설치/사용법 설명이 부족합니다"))

        return results
