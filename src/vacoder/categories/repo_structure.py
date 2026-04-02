"""Repository Structure category - 8 checklist items."""

from __future__ import annotations

import re
from pathlib import Path

from vacoder.categories.base import BaseCategory
from vacoder.core.checklist import ChecklistItem, ChecklistResult

CATEGORY = "레포 구조"

ITEMS = [
    ChecklistItem("4.1", ".gitignore 존재", ".gitignore 파일이 존재하는가", "A", CATEGORY),
    ChecklistItem("4.2", "모듈화 구조", "소스 코드가 디렉토리로 모듈화되어 있는가", "B", CATEGORY),
    ChecklistItem("4.3", "락파일 존재", "package-lock.json/yarn.lock/poetry.lock 등 락파일이 존재하는가", "A", CATEGORY),
    ChecklistItem("4.4", "디렉토리 네이밍 일관성", "디렉토리 네이밍이 일관된 컨벤션을 따르는가", "B", CATEGORY),
    ChecklistItem("4.5", "모노레포 설정", "모노레포 시 워크스페이스 도구가 설정되어 있는가", "A", CATEGORY),
    ChecklistItem("4.6", "src 레이아웃", "src/ 또는 명확한 소스 루트 디렉토리가 있는가", "A", CATEGORY),
    ChecklistItem("4.7", "설정 파일 분리", "설정 파일이 루트에 적절히 분리되어 있는가", "B", CATEGORY),
    ChecklistItem("4.8", "빌드 출력 제외", "빌드 출력(dist/build/out)이 gitignore에 포함되어 있는가", "B", CATEGORY),
]

LOCK_FILES = [
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "poetry.lock", "Pipfile.lock", "Cargo.lock",
    "Gemfile.lock", "go.sum", "composer.lock",
]

MONOREPO_TOOLS = [
    "pnpm-workspace.yaml", "lerna.json", "nx.json",
    "turbo.json", "rush.json",
]

SOURCE_ROOTS = ["src", "lib", "app", "packages", "apps", "cmd"]

BUILD_OUTPUT_PATTERNS = re.compile(r"(?:^|\n)\s*/?(?:dist|build|out|target|\.next|__pycache__)\s*/?", re.MULTILINE)


def _read_file(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, PermissionError, UnicodeDecodeError):
        return None


def _is_monorepo(repo_path: Path) -> bool:
    indicators = list(repo_path.glob("*/package.json")) + list(repo_path.glob("*/pyproject.toml"))
    return len(indicators) >= 2 or any((repo_path / t).exists() for t in MONOREPO_TOOLS)


def _check_naming_consistency(repo_path: Path) -> bool:
    """Check if top-level directories use consistent naming convention."""
    dirs = [
        d.name for d in repo_path.iterdir()
        if d.is_dir() and not d.name.startswith(".")
    ]
    if len(dirs) < 2:
        return True

    snake = re.compile(r"^[a-z][a-z0-9_]*$")
    camel = re.compile(r"^[a-z][a-zA-Z0-9]*$")
    kebab = re.compile(r"^[a-z][a-z0-9-]*$")

    for pattern in [snake, camel, kebab]:
        if all(pattern.match(d) for d in dirs):
            return True
    return False


def _check_modularization(repo_path: Path) -> bool:
    """Check if source code is organized in subdirectories."""
    src_dirs = [d for d in repo_path.iterdir() if d.is_dir() and not d.name.startswith(".")]
    if not src_dirs:
        return False
    for d in src_dirs:
        code_files = list(d.glob("*.py")) + list(d.glob("*.ts")) + list(d.glob("*.js")) + list(d.glob("*.java"))
        if code_files:
            return True
    return False


def _check_config_separation(repo_path: Path) -> bool:
    """Check if config files are at root level (not mixed into source)."""
    config_extensions = {".json", ".yaml", ".yml", ".toml", ".ini", ".cfg"}
    root_configs = [
        f for f in repo_path.iterdir()
        if f.is_file() and f.suffix in config_extensions
    ]
    return len(root_configs) >= 1


class RepoStructureCategory(BaseCategory):
    """Analyzes repository structure and organization."""

    name = CATEGORY
    description = "레포지토리의 디렉토리 구조, 네이밍 일관성, 모듈화 수준을 분석합니다."
    weight = 1.0

    def analyze(self, repo_path: Path) -> list[ChecklistResult]:
        results: list[ChecklistResult] = []

        # 4.1 .gitignore
        has_gitignore = (repo_path / ".gitignore").exists()
        results.append(ChecklistResult(
            ITEMS[0], "PASS" if has_gitignore else "FAIL",
            None if has_gitignore else ".gitignore 파일이 없습니다",
        ))

        # 4.2 모듈화
        has_modular = _check_modularization(repo_path)
        results.append(ChecklistResult(
            ITEMS[1], "PASS" if has_modular else "FAIL",
            None if has_modular else "소스 코드가 디렉토리로 모듈화되지 않았습니다",
        ))

        # 4.3 락파일
        has_lock = any((repo_path / f).exists() for f in LOCK_FILES)
        results.append(ChecklistResult(
            ITEMS[2], "PASS" if has_lock else "FAIL",
            None if has_lock else "락파일이 없습니다",
        ))

        # 4.4 네이밍 일관성
        consistent = _check_naming_consistency(repo_path)
        results.append(ChecklistResult(
            ITEMS[3], "PASS" if consistent else "FAIL",
            None if consistent else "디렉토리 네이밍이 혼재되어 있습니다",
        ))

        # 4.5 모노레포 설정
        if not _is_monorepo(repo_path):
            results.append(ChecklistResult(ITEMS[4], "NA", "모노레포가 아닙니다"))
        else:
            has_tool = any((repo_path / t).exists() for t in MONOREPO_TOOLS)
            results.append(ChecklistResult(
                ITEMS[4], "PASS" if has_tool else "FAIL",
                None if has_tool else "모노레포이지만 워크스페이스 도구 설정이 없습니다",
            ))

        # 4.6 src 레이아웃
        has_src = any((repo_path / d).is_dir() for d in SOURCE_ROOTS)
        results.append(ChecklistResult(
            ITEMS[5], "PASS" if has_src else "FAIL",
            None if has_src else "src/ 또는 명확한 소스 루트가 없습니다",
        ))

        # 4.7 설정 파일 분리
        has_config_sep = _check_config_separation(repo_path)
        results.append(ChecklistResult(
            ITEMS[6], "PASS" if has_config_sep else "FAIL",
            None if has_config_sep else "루트에 설정 파일이 없습니다",
        ))

        # 4.8 빌드 출력 제외
        gitignore = _read_file(repo_path / ".gitignore")
        if gitignore is None:
            results.append(ChecklistResult(ITEMS[7], "NA", ".gitignore 없음"))
        elif BUILD_OUTPUT_PATTERNS.search(gitignore):
            results.append(ChecklistResult(ITEMS[7], "PASS"))
        else:
            results.append(ChecklistResult(ITEMS[7], "FAIL", "빌드 출력 디렉토리가 gitignore에 없습니다"))

        return results
