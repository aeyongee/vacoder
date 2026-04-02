"""Scanner engine - orchestrates category analysis."""

from __future__ import annotations

from pathlib import Path

from vacoder.categories.base import BaseCategory
from vacoder.categories.agent_config import AgentConfigCategory
from vacoder.categories.code_quality import CodeQualityCategory
from vacoder.categories.documentation import DocumentationCategory
from vacoder.categories.project_context import ProjectContextCategory
from vacoder.categories.repo_structure import RepoStructureCategory
from vacoder.core.scorer import (
    CategoryScore,
    ScanReport,
    calculate_category_score,
    calculate_overall_score,
)


def get_default_categories() -> list[BaseCategory]:
    """Return all registered categories."""
    return [
        ProjectContextCategory(),
        CodeQualityCategory(),
        AgentConfigCategory(),
        RepoStructureCategory(),
        DocumentationCategory(),
    ]


def scan(repo_path: Path, categories: list[BaseCategory] | None = None) -> ScanReport:
    """Run all categories against the given repository path."""
    if categories is None:
        categories = get_default_categories()

    all_results = []
    category_scores: list[tuple[CategoryScore, float]] = []

    for cat in categories:
        results = cat.analyze(repo_path)
        all_results.extend(results)
        cs = calculate_category_score(cat.name, results)
        category_scores.append((cs, cat.weight))

    overall = calculate_overall_score(category_scores)

    return ScanReport(
        categories=[cs for cs, _ in category_scores],
        overall_score=overall,
        results=all_results,
    )
