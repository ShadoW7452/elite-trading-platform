"""Quantity primitive used for order and position semantics."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True, slots=True)
class Quantity:
    """Immutable decimal quantity wrapper."""

    value: Decimal

    def is_positive(self) -> bool:
        return self.value > 0
