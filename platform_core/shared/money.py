"""Money primitive for domain-safe arithmetic."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

TWOPLACES = Decimal("0.01")


@dataclass(frozen=True, slots=True)
class Money:
    """Immutable money value object."""

    amount: Decimal
    currency: str = "USD"

    def normalized(self) -> "Money":
        """Return a normalized money value rounded to two decimals."""
        return Money(self.amount.quantize(TWOPLACES, rounding=ROUND_HALF_UP), self.currency)
