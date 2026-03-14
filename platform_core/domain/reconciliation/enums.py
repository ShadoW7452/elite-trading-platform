"""Reconciliation domain enums."""
from __future__ import annotations

from enum import Enum


class ReconciliationSeverity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ReconciliationScope(str, Enum):
    PLATFORM = "PLATFORM"
    ACCOUNT = "ACCOUNT"
    STRATEGY = "STRATEGY"
    SYMBOL = "SYMBOL"


class ReconciliationRunType(str, Enum):
    STARTUP = "STARTUP"
    PERIODIC = "PERIODIC"
    POST_FILL = "POST_FILL"
    PRE_LIVE_PROMOTION = "PRE_LIVE_PROMOTION"
    POST_INCIDENT = "POST_INCIDENT"


class ReconciliationRunStatus(str, Enum):
    STARTED = "STARTED"
    SUCCEEDED = "SUCCEEDED"
    FAILED = "FAILED"


def severity_rank(severity: ReconciliationSeverity) -> int:
    ranks = {
        ReconciliationSeverity.INFO: 1,
        ReconciliationSeverity.WARNING: 2,
        ReconciliationSeverity.HIGH: 3,
        ReconciliationSeverity.CRITICAL: 4,
    }
    return ranks[severity]
