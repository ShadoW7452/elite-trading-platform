"""Typed MVP risk policy."""
from __future__ import annotations

from decimal import Decimal
from typing import FrozenSet

from pydantic import BaseModel, Field, field_validator

from platform_core.domain.reconciliation import ReconciliationSeverity
from platform_core.shared import PlatformState


class MvpRiskPolicy(BaseModel):
    policy_version: str = Field(description="Immutable policy version identifier.")
    allowed_live_states: FrozenSet[PlatformState] = Field(
        default=frozenset(
            {
                PlatformState.LIVE_LIMITED,
                PlatformState.LIVE_NORMAL,
                PlatformState.LIVE_RESTRICTED,
            }
        )
    )
    confidence_min: Decimal = Field(default=Decimal("0.55"))
    max_risk_per_trade_pct: Decimal = Field(default=Decimal("0.005"))
    min_executable_quantity: Decimal = Field(default=Decimal("0.001"))
    quantity_step: Decimal = Field(default=Decimal("0.001"))
    portfolio_snapshot_max_staleness_seconds: int = Field(default=500)
    reconciliation_health_max_staleness_seconds: int = Field(default=2)
    block_on_reconciliation_severities: FrozenSet[ReconciliationSeverity] = Field(
        default=frozenset({ReconciliationSeverity.HIGH, ReconciliationSeverity.CRITICAL})
    )
    stop_loss_required: bool = Field(default=True)
    auto_resize_enabled: bool = Field(default=True)
    defensive_band_risk_multiplier: Decimal = Field(default=Decimal("0.50"))
    severe_band_risk_multiplier: Decimal = Field(default=Decimal("0.25"))

    @field_validator(
        "confidence_min",
        "max_risk_per_trade_pct",
        "min_executable_quantity",
        "quantity_step",
        "defensive_band_risk_multiplier",
        "severe_band_risk_multiplier",
    )
    @classmethod
    def validate_positive_decimals(cls, value: Decimal) -> Decimal:
        if value <= 0:
            raise ValueError("Threshold values must be positive.")
        return value

    @field_validator("portfolio_snapshot_max_staleness_seconds", "reconciliation_health_max_staleness_seconds")
    @classmethod
    def validate_positive_ints(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("Staleness thresholds must be positive.")
        return value
