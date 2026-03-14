"""Execution-domain models."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from .enums import (
    ExecutionOutcomeType,
    ExecutionOrderSide,
    IdempotencyState,
    OrderLifecycleState,
    OrderQueryResultType,
)


@dataclass(frozen=True, slots=True)
class ApprovedExecutionIntent:
    approved_intent_id: str
    account_id: str
    symbol: str
    side: ExecutionOrderSide
    order_type: str
    approved_quantity: Decimal
    intended_price: Decimal | None
    approved_at: datetime
    expires_at: datetime
    correlation_id: str
    is_protective_order: bool = False


@dataclass(frozen=True, slots=True)
class ExecutionRequest:
    execution_request_id: str
    approved_intent_id: str
    client_request_id: str
    symbol: str
    side: ExecutionOrderSide
    order_type: str
    approved_quantity: Decimal
    intended_price: Decimal | None
    state: OrderLifecycleState
    idempotency_state: IdempotencyState
    correlation_id: str
    created_at: datetime


@dataclass(frozen=True, slots=True)
class ExecutionOutcome:
    outcome_type: ExecutionOutcomeType
    external_order_id: str | None = None
    message: str | None = None


@dataclass(frozen=True, slots=True)
class OrderQueryResult:
    result_type: OrderQueryResultType
    external_order_id: str | None = None
    message: str | None = None
