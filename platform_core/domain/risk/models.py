"""Risk-domain models."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from platform_core.domain.portfolio import OrderSide
from platform_core.shared import PlatformState

from .enums import (
    CooldownScope,
    CooldownState,
    DependencyHealth,
    DrawdownBand,
    KillSwitchState,
    RiskDecisionType,
    RiskReasonCode,
)


@dataclass(frozen=True, slots=True)
class RiskTradeIntent:
    trade_intent_id: str
    account_id: str
    symbol: str
    side: OrderSide
    proposed_quantity: Decimal
    intended_entry_price: Decimal | None
    stop_loss_price: Decimal | None
    confidence_score: Decimal


@dataclass(frozen=True, slots=True)
class CooldownContext:
    scope: CooldownScope
    state: CooldownState


@dataclass(frozen=True, slots=True)
class RiskDependencySnapshot:
    platform_state: PlatformState
    kill_switch_state: KillSwitchState
    drawdown_band: DrawdownBand
    cooldown_state: CooldownState
    dependency_health: DependencyHealth
    evaluated_at: datetime


@dataclass(frozen=True, slots=True)
class RiskDecision:
    decision_type: RiskDecisionType
    approved_quantity: Decimal
    reason_codes: tuple[RiskReasonCode, ...]
    policy_version: str
    drawdown_band: DrawdownBand
