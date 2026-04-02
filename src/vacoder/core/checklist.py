"""Checklist data models."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class ChecklistItem:
    """Definition of a single checklist item."""

    id: str  # e.g. "1.1"
    name: str
    description: str
    tier: Literal["A", "B"]  # A=existence, B=quality heuristic
    category: str


@dataclass
class ChecklistResult:
    """Result of evaluating a single checklist item."""

    item: ChecklistItem
    status: Literal["PASS", "FAIL", "NA"]
    detail: str | None = None
