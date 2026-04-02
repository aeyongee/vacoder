"""Code Quality category - 12 checklist items for code quality guardrails."""

from __future__ import annotations

import re
from pathlib import Path

from vacoder.categories.base import BaseCategory
from vacoder.core.checklist import ChecklistItem, ChecklistResult

CATEGORY = "코드 품질 가드레일"

ITEMS = [
    ChecklistItem("2.1", "린터 설정 존재", "ESLint/Ruff/Flake8 등 린터 설정 파일이 존재하는가", "A", CATEGORY),
    ChecklistItem("2.2", "포매터 설정 존재", "Prettier/Black/Ruff format 등 포매터 설정이 존재하는가", "A", CATEGORY),
    ChecklistItem("2.3", "테스트 프레임워크 설정", "pytest/Jest/JUnit 등 테스트 설정이 존재하는가", "A", CATEGORY),
    ChecklistItem("2.4", "CI/CD 파이프라인", "GitHub Actions/GitLab CI 등 CI 설정이 존재하는가", "A", CATEGORY),
    ChecklistItem("2.5", "pre-commit 훅", "pre-commit 또는 husky 등 git hook 설정이 존재하는가", "A", CATEGORY),
    ChecklistItem("2.6", "타입 체크 설정", "TypeScript/mypy/pyright 등 타입 체크 설정이 존재하는가", "A", CATEGORY),
    ChecklistItem("2.7", "에디터 설정", ".editorconfig 파일이 존재하는가", "A", CATEGORY),
    ChecklistItem("2.8", "테스트 스크립트 존재", "package.json/Makefile 등에 테스트 실행 스크립트가 있는가", "B", CATEGORY),
    ChecklistItem("2.9", "린트 스크립트 존재", "package.json/Makefile 등에 린트 실행 스크립트가 있는가", "B", CATEGORY),
    ChecklistItem("2.10", "커버리지 설정", "커버리지 임계값 설정이 존재하는가", "B", CATEGORY),
    ChecklistItem("2.11", "커스텀 린트 규칙", "린터에 프로젝트 맞춤 규칙이 설정되어 있는가", "B", CATEGORY),
    ChecklistItem("2.12", "보안 스캔 도구", "보안 스캔 도구(Snyk/Trivy/Bandit 등)가 설정되어 있는가", "A", CATEGORY),
]

# Linter config files
LINTER_FILES = [
    ".eslintrc", ".eslintrc.js", ".eslintrc.json", ".eslintrc.yml", ".eslintrc.yaml",
    "eslint.config.js", "eslint.config.mjs", "eslint.config.ts",
    ".flake8", "ruff.toml", ".ruff.toml",
    ".pylintrc", "pylintrc",
    ".rubocop.yml",
    ".golangci.yml", ".golangci.yaml",
    "biome.json", "biome.jsonc",
]

# Formatter config files
FORMATTER_FILES = [
    ".prettierrc", ".prettierrc.js", ".prettierrc.json", ".prettierrc.yml", ".prettierrc.yaml",
    "prettier.config.js", "prettier.config.mjs",
    "biome.json", "biome.jsonc",
    ".editorconfig",
]

# Test framework indicators
TEST_INDICATORS = [
    "jest.config.js", "jest.config.ts", "jest.config.mjs",
    "vitest.config.js", "vitest.config.ts", "vitest.config.mjs",
    "pytest.ini", "setup.cfg", "conftest.py",
    ".mocharc.yml", ".mocharc.json",
    "karma.conf.js",
    "phpunit.xml",
]

CI_DIRS = [".github/workflows", ".gitlab-ci.yml", ".circleci", "Jenkinsfile", ".travis.yml"]

PRE_COMMIT_FILES = [".pre-commit-config.yaml", ".husky"]

TYPE_CHECK_FILES = [
    "tsconfig.json",
    "mypy.ini", ".mypy.ini",
    "pyrightconfig.json",
    ".flowconfig",
]

SECURITY_SCAN_FILES = [
    ".snyk", ".trivyignore", "bandit.yaml", ".bandit",
    ".semgrepignore", ".semgrep.yml",
]

COVERAGE_PATTERNS = re.compile(
    r"(?:coverageThreshold|--cov-fail-under|fail_under|minimum_coverage|"
    r"coverage.*threshold|min.*coverage|branches.*\d+|lines.*\d+)",
    re.IGNORECASE,
)

TEST_SCRIPT_PATTERN = re.compile(r'"test[^"]*"\s*:', re.IGNORECASE)
LINT_SCRIPT_PATTERN = re.compile(r'"lint[^"]*"\s*:', re.IGNORECASE)


def _exists_any(repo_path: Path, filenames: list[str]) -> bool:
    """Check if any of the given files/dirs exist."""
    for f in filenames:
        if (repo_path / f).exists():
            return True
    return False


def _has_in_pyproject(repo_path: Path, section: str) -> bool:
    """Check if pyproject.toml contains a given section string."""
    pp = repo_path / "pyproject.toml"
    if not pp.exists():
        return False
    try:
        content = pp.read_text(encoding="utf-8")
        return section in content
    except (PermissionError, UnicodeDecodeError):
        return False


def _read_file(path: Path) -> str | None:
    try:
        return path.read_text(encoding="utf-8")
    except (FileNotFoundError, PermissionError, UnicodeDecodeError):
        return None


def _check_scripts(repo_path: Path, pattern: re.Pattern) -> bool:
    """Check package.json or Makefile for matching scripts."""
    pkg = _read_file(repo_path / "package.json")
    if pkg and pattern.search(pkg):
        return True
    makefile = _read_file(repo_path / "Makefile")
    if makefile and pattern.search(makefile):
        return True
    return False


def _check_coverage_config(repo_path: Path) -> bool:
    """Check if coverage threshold is configured."""
    for fname in ["package.json", "jest.config.js", "jest.config.ts",
                   "vitest.config.js", "vitest.config.ts", "pyproject.toml",
                   "setup.cfg", "pytest.ini", ".coveragerc"]:
        content = _read_file(repo_path / fname)
        if content and COVERAGE_PATTERNS.search(content):
            return True
    return False


def _check_custom_lint_rules(repo_path: Path) -> bool:
    """Check if linter has custom rules configured (not just defaults)."""
    for fname in LINTER_FILES:
        content = _read_file(repo_path / fname)
        if content and len(content.strip()) > 50:
            return True
    if _has_in_pyproject(repo_path, "[tool.ruff"):
        return True
    return False


class CodeQualityCategory(BaseCategory):
    """Analyzes code quality guardrails."""

    name = CATEGORY
    description = "린터, 포매터, 테스트, CI 등 코드 품질 도구 설정을 분석합니다."
    weight = 1.0

    def analyze(self, repo_path: Path) -> list[ChecklistResult]:
        results: list[ChecklistResult] = []

        # 2.1 린터
        has_linter = _exists_any(repo_path, LINTER_FILES) or _has_in_pyproject(repo_path, "[tool.ruff")
        results.append(ChecklistResult(
            ITEMS[0], "PASS" if has_linter else "FAIL",
            None if has_linter else "린터 설정 파일이 없습니다",
        ))

        # 2.2 포매터
        has_formatter = _exists_any(repo_path, FORMATTER_FILES) or _has_in_pyproject(repo_path, "[tool.black")
        results.append(ChecklistResult(
            ITEMS[1], "PASS" if has_formatter else "FAIL",
            None if has_formatter else "포매터 설정 파일이 없습니다",
        ))

        # 2.3 테스트 프레임워크
        pkg_content = _read_file(repo_path / "package.json")
        has_pkg_test = pkg_content is not None and any(
            k in pkg_content for k in ['"jest"', '"vitest"', '"mocha"']
        )
        has_test = _exists_any(repo_path, TEST_INDICATORS) or _has_in_pyproject(repo_path, "[tool.pytest") or has_pkg_test
        results.append(ChecklistResult(
            ITEMS[2], "PASS" if has_test else "FAIL",
            None if has_test else "테스트 프레임워크 설정이 없습니다",
        ))

        # 2.4 CI/CD
        has_ci = _exists_any(repo_path, CI_DIRS)
        results.append(ChecklistResult(
            ITEMS[3], "PASS" if has_ci else "FAIL",
            None if has_ci else "CI/CD 설정이 없습니다",
        ))

        # 2.5 pre-commit
        has_precommit = _exists_any(repo_path, PRE_COMMIT_FILES)
        results.append(ChecklistResult(
            ITEMS[4], "PASS" if has_precommit else "FAIL",
            None if has_precommit else "pre-commit/husky 설정이 없습니다",
        ))

        # 2.6 타입 체크
        has_typecheck = _exists_any(repo_path, TYPE_CHECK_FILES) or _has_in_pyproject(repo_path, "[tool.mypy")
        results.append(ChecklistResult(
            ITEMS[5], "PASS" if has_typecheck else "FAIL",
            None if has_typecheck else "타입 체크 설정이 없습니다",
        ))

        # 2.7 에디터 설정
        has_editorconfig = (repo_path / ".editorconfig").exists()
        results.append(ChecklistResult(
            ITEMS[6], "PASS" if has_editorconfig else "FAIL",
            None if has_editorconfig else ".editorconfig 파일이 없습니다",
        ))

        # 2.8 테스트 스크립트
        has_test_script = _check_scripts(repo_path, TEST_SCRIPT_PATTERN) or _has_in_pyproject(repo_path, "[tool.pytest")
        results.append(ChecklistResult(
            ITEMS[7], "PASS" if has_test_script else "FAIL",
            None if has_test_script else "테스트 실행 스크립트가 없습니다",
        ))

        # 2.9 린트 스크립트
        has_lint_script = _check_scripts(repo_path, LINT_SCRIPT_PATTERN) or _has_in_pyproject(repo_path, "[tool.ruff")
        results.append(ChecklistResult(
            ITEMS[8], "PASS" if has_lint_script else "FAIL",
            None if has_lint_script else "린트 실행 스크립트가 없습니다",
        ))

        # 2.10 커버리지 설정
        has_coverage = _check_coverage_config(repo_path)
        results.append(ChecklistResult(
            ITEMS[9], "PASS" if has_coverage else "FAIL",
            None if has_coverage else "커버리지 임계값 설정이 없습니다",
        ))

        # 2.11 커스텀 린트 규칙
        has_custom = _check_custom_lint_rules(repo_path)
        results.append(ChecklistResult(
            ITEMS[10], "PASS" if has_custom else "FAIL",
            None if has_custom else "린터에 프로젝트 맞춤 규칙이 없습니다",
        ))

        # 2.12 보안 스캔 도구
        has_security = _exists_any(repo_path, SECURITY_SCAN_FILES)
        results.append(ChecklistResult(
            ITEMS[11], "PASS" if has_security else "FAIL",
            None if has_security else "보안 스캔 도구 설정이 없습니다",
        ))

        return results
