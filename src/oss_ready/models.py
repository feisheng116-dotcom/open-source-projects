"""Data models used by oss-ready."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


STATUS_PASS = "pass"
STATUS_WARN = "warn"
STATUS_FAIL = "fail"
STATUS_SKIP = "skip"
VALID_STATUSES = (STATUS_PASS, STATUS_WARN, STATUS_FAIL, STATUS_SKIP)


@dataclass(frozen=True)
class Outcome:
    """Result returned by an individual check before scoring."""

    status: str
    message: str
    suggestion: str = ""
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class CheckResult:
    """Scored check result included in a report."""

    id: str
    title: str
    category: str
    weight: int
    points: int
    status: str
    message: str
    suggestion: str = ""
    details: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "title": self.title,
            "category": self.category,
            "weight": self.weight,
            "points": self.points,
            "status": self.status,
            "message": self.message,
            "suggestion": self.suggestion,
            "details": self.details,
        }


@dataclass(frozen=True)
class Report:
    """Complete repository audit report."""

    target: str
    repository: str
    score: int
    earned: int
    possible: int
    grade: str
    results: List[CheckResult]

    def count(self, status: str) -> int:
        return sum(1 for result in self.results if result.status == status)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "schema_version": 1,
            "target": self.target,
            "repository": self.repository,
            "score": self.score,
            "earned": self.earned,
            "possible": self.possible,
            "grade": self.grade,
            "counts": {status: self.count(status) for status in VALID_STATUSES},
            "results": [result.to_dict() for result in self.results],
        }


def grade_for(score: int) -> str:
    """Return a human-readable grade for a 0-100 score."""

    if score >= 90:
        return "Excellent"
    if score >= 75:
        return "Good"
    if score >= 50:
        return "Needs work"
    return "Early stage"
