"""Portfolio and accounting enums."""
from __future__ import annotations

from enum import Enum


class LedgerDirection(str, Enum):
    DEBIT = "DEBIT"
    CREDIT = "CREDIT"


class PositionSide(str, Enum):
    LONG = "LONG"
    SHORT = "SHORT"
    FLAT = "FLAT"


class CapitalBucket(str, Enum):
    PROTECTED = "PROTECTED"
    RESERVE = "RESERVE"
    EXPERIMENTAL = "EXPERIMENTAL"
    VALIDATED_LIVE = "VALIDATED_LIVE"


class RiskBudgetStatus(str, Enum):
    RESERVED = "RESERVED"
    RELEASED = "RELEASED"
    ADJUSTED = "ADJUSTED"


class OrderSide(str, Enum):
    BUY = "BUY"
    SELL = "SELL"


class OrderStatus(str, Enum):
    CREATED = "CREATED"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    PARTIALLY_FILLED = "PARTIALLY_FILLED"
    FILLED = "FILLED"
    CANCELED = "CANCELED"
    REJECTED = "REJECTED"
    EXPIRED = "EXPIRED"
