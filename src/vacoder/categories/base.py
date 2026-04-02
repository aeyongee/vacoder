"""Base category abstract class."""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from vacoder.core.checklist import ChecklistResult


class BaseCategory(ABC):
    """Abstract base for analysis categories."""

    name: str
    description: str
    weight: float = 1.0

    @abstractmethod
    def analyze(self, repo_path: Path) -> list[ChecklistResult]:
        """Analyze the repository and return results for each checklist item."""
