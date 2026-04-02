"""Score calculation from checklist results."""

from __future__ import annotations

from dataclasses import dataclass

from vacoder.core.checklist import ChecklistResult


@dataclass
class CategoryScore:
    """Score for a single category."""

    name: str
    score: float  # 0-100
    passed: int
    failed: int
    na: int
    total: int  # passed + failed (excluding NA)


@dataclass
class ScanReport:
    """Complete scan report."""

    categories: list[CategoryScore]
    overall_score: float  # weighted average 0-100
    results: list[ChecklistResult]


def calculate_category_score(
    name: str, results: list[ChecklistResult]
) -> CategoryScore:
    """Calculate score for a single category.

    NA items are excluded from the denominator.
    """
    passed = sum(1 for r in results if r.status == "PASS")
    failed = sum(1 for r in results if r.status == "FAIL")
    na = sum(1 for r in results if r.status == "NA")
    total = passed + failed

    score = (passed / total * 100) if total > 0 else 0.0

    return CategoryScore(
        name=name,
        score=round(score, 1),
        passed=passed,
        failed=failed,
        na=na,
        total=total,
    )


def calculate_overall_score(
    category_scores: list[tuple[CategoryScore, float]],
) -> float:
    """Calculate weighted average of category scores.

    Args:
        category_scores: list of (CategoryScore, weight) tuples.
    """
    total_weight = sum(w for _, w in category_scores if _.total > 0)
    if total_weight == 0:
        return 0.0

    weighted_sum = sum(cs.score * w for cs, w in category_scores if cs.total > 0)
    return round(weighted_sum / total_weight, 1)
