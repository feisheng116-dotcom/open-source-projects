"""Audit a repository's open-source readiness."""

__version__ = "0.1.0"

from .models import CheckResult, Outcome, Report, grade_for
from .scanner import audit_repository

__all__ = [
    "__version__",
    "CheckResult",
    "Outcome",
    "Report",
    "audit_repository",
    "grade_for",
]
