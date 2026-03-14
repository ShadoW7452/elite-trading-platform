"""Execution foundation service."""
from __future__ import annotations

from datetime import UTC, datetime
from decimal import Decimal
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from platform_core.domain.execution import (
    ApprovedExecutionIntent,
    ExecutionAnomalyType,
    ExecutionOutcome,
    ExecutionOutcomeType,
    ExecutionOrderSide,
    ExecutionRequest,
    IdempotencyState,
    OrderLifecycleState,
    OrderQueryResult,
    OrderQueryResultType,
)
from platform_core.infrastructure.db.models import (
    ExecutionOrderRecord,
    ExecutionRequestRecord,
    Order as AccountingOrder,
)
from platform_core.services.execution_anomaly_service import ExecutionAnomalyService
from platform_core.services.fill_posting_service import FillPostingService


class InvalidExecutionInputError(TypeError):
    pass


class DuplicateExecutionAttemptError(RuntimeError):
    pass


class StaleApprovedIntentError(RuntimeError):
    pass


class QueryBeforeRetryRequiredError(RuntimeError):
    pass


class InvalidApprovedQuantityError(ValueError):
    pass


class ExecutionAdapterProtocol(Protocol):
    def submit_order(self, intent: ApprovedExecutionIntent, client_request_id: str) -> ExecutionOutcome:
        ...

    def query_order_by_client_request_id(self, client_request_id: str) -> OrderQueryResult:
        ...


class ExecutionService:
    def __init__(
        self,
        *,
        fill_posting_service: FillPostingService | None = None,
        anomaly_service: ExecutionAnomalyService | None = None,
    ) -> None:
        self._fill_posting_service = fill_posting_service or FillPostingService()
        self._anomaly_service = anomaly_service or ExecutionAnomalyService()

    def submit_approved_intent(
        self,
        db: Session,
        *,
        approved_intent: ApprovedExecutionIntent,
        adapter: ExecutionAdapterProtocol,
        now: datetime | None = None,
    ) -> ExecutionRequest:
        if not isinstance(approved_intent, ApprovedExecutionIntent):
            raise InvalidExecutionInputError(ExecutionAnomalyType.INVALID_INPUT_TYPE.value)
        if approved_intent.approved_quantity <= Decimal("0"):
            raise InvalidApprovedQuantityError("approved_quantity must be strictly positive.")
        current_time = now or datetime.now(UTC)
        if approved_intent.expires_at <= current_time:
            raise StaleApprovedIntentError(ExecutionAnomalyType.STALE_APPROVED_INTENT.value)
        existing_request = db.scalar(select(ExecutionRequestRecord).where(ExecutionRequestRecord.approved_intent_id == approved_intent.approved_intent_id))
        if existing_request is not None:
            self._handle_existing_request_for_retry(db, existing_request, adapter)
            self._anomaly_service.record_anomaly(
                db,
                approved_intent_id=existing_request.approved_intent_id,
                account_id=existing_request.account_id,
                symbol=existing_request.symbol,
                anomaly_type=ExecutionAnomalyType.DUPLICATE_ATTEMPT_BLOCKED,
                message="Duplicate execution attempt detected for approved intent.",
                correlation_id=existing_request.correlation_id,
                trigger_reconciliation=False,
            )
            raise DuplicateExecutionAttemptError(ExecutionAnomalyType.DUPLICATE_ATTEMPT_BLOCKED.value)
        execution_request_id = approved_intent.approved_intent_id + "-exec"
        client_request_id = approved_intent.approved_intent_id + "-client"
        request_record = ExecutionRequestRecord(
            execution_request_id=execution_request_id,
            approved_intent_id=approved_intent.approved_intent_id,
            account_id=approved_intent.account_id,
            symbol=approved_intent.symbol,
            side=approved_intent.side,
            order_type=approved_intent.order_type,
            approved_quantity=approved_intent.approved_quantity,
            intended_price=approved_intent.intended_price,
            client_request_id=client_request_id,
            lifecycle_state=OrderLifecycleState.PENDING_SUBMIT,
            idempotency_state=IdempotencyState.RESERVED,
            correlation_id=approved_intent.correlation_id,
        )
        order_record = ExecutionOrderRecord(
            order_id=approved_intent.approved_intent_id + "-order",
            approved_intent_id=approved_intent.approved_intent_id,
            account_id=approved_intent.account_id,
            symbol=approved_intent.symbol,
            side=approved_intent.side,
            order_type=approved_intent.order_type,
            approved_quantity=approved_intent.approved_quantity,
            filled_quantity=Decimal("0"),
            remaining_open_quantity=approved_intent.approved_quantity,
            intended_price=approved_intent.intended_price,
            lifecycle_state=OrderLifecycleState.PENDING_SUBMIT,
            is_protective_order=approved_intent.is_protective_order,
            correlation_id=approved_intent.correlation_id,
        )
        db.add(request_record)
        db.add(order_record)
        db.flush()
        outcome = adapter.submit_order(approved_intent, client_request_id)
        self._apply_submission_outcome(db, request_record, order_record, outcome)
        db.flush()
        return ExecutionRequest(
            execution_request_id=request_record.execution_request_id,
            approved_intent_id=request_record.approved_intent_id,
            client_request_id=request_record.client_request_id,
            symbol=request_record.symbol,
            side=ExecutionOrderSide(request_record.side),
            order_type=request_record.order_type,
            approved_quantity=Decimal(request_record.approved_quantity),
            intended_price=(Decimal(request_record.intended_price) if request_record.intended_price is not None else None),
            state=OrderLifecycleState(request_record.lifecycle_state),
            idempotency_state=IdempotencyState(request_record.idempotency_state),
            correlation_id=request_record.correlation_id,
            created_at=request_record.created_at,
        )

    def apply_partial_fill(self, db: Session, *, approved_intent_id: str, fill_quantity: Decimal) -> ExecutionOrderRecord:
        order_record = db.scalar(select(ExecutionOrderRecord).where(ExecutionOrderRecord.approved_intent_id == approved_intent_id))
        if order_record is None:
            raise LookupError(f"Execution order for approved intent {approved_intent_id} not found.")
        new_filled_quantity = Decimal(order_record.filled_quantity) + fill_quantity
        approved_quantity = Decimal(order_record.approved_quantity)
        remaining = approved_quantity - new_filled_quantity
        if remaining < Decimal("0"):
            self._anomaly_service.record_anomaly(
                db,
                approved_intent_id=approved_intent_id,
                account_id=order_record.account_id,
                symbol=order_record.symbol,
                anomaly_type=ExecutionAnomalyType.PARTIAL_FILL_INCONSISTENT,
                message="Partial fill quantity exceeds approved remaining quantity.",
                correlation_id=order_record.correlation_id,
                trigger_reconciliation=True,
            )
            raise ValueError("Fill quantity exceeds approved quantity.")
        order_record.filled_quantity = new_filled_quantity
        order_record.remaining_open_quantity = remaining
        order_record.lifecycle_state = OrderLifecycleState.FILLED if remaining == Decimal("0") else OrderLifecycleState.PARTIALLY_FILLED
        db.flush()
        return order_record

    def record_fill_for_execution_order(self, db: Session, *, approved_intent_id: str, venue_order_id: str, venue_fill_id: str | None, fill_quantity: Decimal, fill_price: Decimal, fee_amount: Decimal, correlation_id: str, venue_timestamp: datetime | None = None) -> ExecutionOrderRecord:
        order_record = db.scalar(select(ExecutionOrderRecord).where(ExecutionOrderRecord.approved_intent_id == approved_intent_id))
        if order_record is None:
            raise LookupError(f"Execution order for approved intent {approved_intent_id} not found.")
        if fill_quantity <= Decimal("0"):
            raise ValueError("fill_quantity must be strictly positive.")
        remaining_open = Decimal(order_record.remaining_open_quantity)
        if fill_quantity > remaining_open:
            self._anomaly_service.record_anomaly(
                db,
                approved_intent_id=approved_intent_id,
                account_id=order_record.account_id,
                symbol=order_record.symbol,
                anomaly_type=ExecutionAnomalyType.PARTIAL_FILL_INCONSISTENT,
                message="Incoming fill exceeds current remaining open quantity.",
                correlation_id=correlation_id,
                trigger_reconciliation=True,
            )
            raise ValueError("Incoming fill exceeds remaining open quantity.")
        accounting_order = db.scalar(select(AccountingOrder).where(AccountingOrder.risk_approved_intent_id == approved_intent_id))
        if accounting_order is None:
            self._anomaly_service.record_anomaly(
                db,
                approved_intent_id=approved_intent_id,
                account_id=order_record.account_id,
                symbol=order_record.symbol,
                anomaly_type=ExecutionAnomalyType.ACCOUNTING_ORDER_NOT_FOUND,
                message="Accounting order header was not found for approved intent fill posting.",
                correlation_id=correlation_id,
                trigger_reconciliation=True,
            )
            raise LookupError(f"Accounting order for approved intent {approved_intent_id} not found.")
        fill_result = self._fill_posting_service.post_fill(
            db,
            order_id=accounting_order.order_id,
            venue_order_id=venue_order_id,
            venue_fill_id=venue_fill_id,
            fill_quantity=fill_quantity,
            fill_price=fill_price,
            fee_amount=fee_amount,
            correlation_id=correlation_id,
            venue_timestamp=venue_timestamp,
        )
        if fill_result.created:
            order_record = self.apply_partial_fill(db, approved_intent_id=approved_intent_id, fill_quantity=fill_quantity)
        return order_record

    def protective_order_ignores_stale_cancel(self, order_record: ExecutionOrderRecord) -> bool:
        return bool(order_record.is_protective_order)

    def _handle_existing_request_for_retry(self, db: Session, existing_request: ExecutionRequestRecord, adapter: ExecutionAdapterProtocol) -> None:
        if existing_request.lifecycle_state == OrderLifecycleState.UNCERTAIN:
            order_record = db.scalar(select(ExecutionOrderRecord).where(ExecutionOrderRecord.approved_intent_id == existing_request.approved_intent_id))
            if order_record is None:
                raise LookupError(f"Execution order for approved intent {existing_request.approved_intent_id} not found.")
            query_result = adapter.query_order_by_client_request_id(existing_request.client_request_id)
            existing_request.query_before_retry_required = True
            order_record.external_order_id = query_result.external_order_id
            if query_result.result_type == OrderQueryResultType.ACKNOWLEDGED:
                existing_request.lifecycle_state = OrderLifecycleState.ACKNOWLEDGED
                existing_request.idempotency_state = IdempotencyState.ACKNOWLEDGED
                existing_request.external_order_id = query_result.external_order_id
                order_record.lifecycle_state = OrderLifecycleState.ACKNOWLEDGED
            elif query_result.result_type == OrderQueryResultType.REJECTED:
                existing_request.lifecycle_state = OrderLifecycleState.REJECTED
                existing_request.idempotency_state = IdempotencyState.TERMINAL_FAILURE
                order_record.lifecycle_state = OrderLifecycleState.REJECTED
                order_record.remaining_open_quantity = Decimal("0")
            elif query_result.result_type == OrderQueryResultType.FILLED:
                existing_request.lifecycle_state = OrderLifecycleState.FILLED
                existing_request.idempotency_state = IdempotencyState.TERMINAL_SUCCESS
                existing_request.external_order_id = query_result.external_order_id
                order_record.lifecycle_state = OrderLifecycleState.FILLED
                order_record.filled_quantity = order_record.approved_quantity
                order_record.remaining_open_quantity = Decimal("0")
            elif query_result.result_type == OrderQueryResultType.CANCELED:
                existing_request.lifecycle_state = OrderLifecycleState.CANCELED
                existing_request.idempotency_state = IdempotencyState.TERMINAL_FAILURE
                order_record.lifecycle_state = OrderLifecycleState.CANCELED
                order_record.remaining_open_quantity = Decimal("0")
            else:
                self._anomaly_service.record_anomaly(
                    db,
                    approved_intent_id=existing_request.approved_intent_id,
                    account_id=existing_request.account_id,
                    symbol=existing_request.symbol,
                    anomaly_type=ExecutionAnomalyType.QUERY_BEFORE_RETRY_REQUIRED,
                    message="Query-before-retry did not resolve uncertain execution state.",
                    correlation_id=existing_request.correlation_id,
                    trigger_reconciliation=True,
                )
                db.flush()
                raise QueryBeforeRetryRequiredError(ExecutionAnomalyType.QUERY_BEFORE_RETRY_REQUIRED.value)
            db.flush()
            return

    def _apply_submission_outcome(self, db: Session, request_record: ExecutionRequestRecord, order_record: ExecutionOrderRecord, outcome: ExecutionOutcome) -> None:
        if outcome.outcome_type == ExecutionOutcomeType.ACCEPTED:
            request_record.lifecycle_state = OrderLifecycleState.ACKNOWLEDGED
            request_record.idempotency_state = IdempotencyState.ACKNOWLEDGED
            request_record.external_order_id = outcome.external_order_id
            order_record.lifecycle_state = OrderLifecycleState.ACKNOWLEDGED
            order_record.external_order_id = outcome.external_order_id
        elif outcome.outcome_type == ExecutionOutcomeType.REJECTED:
            request_record.lifecycle_state = OrderLifecycleState.REJECTED
            request_record.idempotency_state = IdempotencyState.TERMINAL_FAILURE
            order_record.lifecycle_state = OrderLifecycleState.REJECTED
            order_record.remaining_open_quantity = Decimal("0")
        else:
            request_record.lifecycle_state = OrderLifecycleState.UNCERTAIN
            request_record.idempotency_state = IdempotencyState.UNCERTAIN
            request_record.external_order_id = outcome.external_order_id
            order_record.lifecycle_state = OrderLifecycleState.UNCERTAIN
            order_record.external_order_id = outcome.external_order_id
            self._anomaly_service.record_anomaly(
                db,
                approved_intent_id=request_record.approved_intent_id,
                account_id=request_record.account_id,
                symbol=request_record.symbol,
                anomaly_type=ExecutionAnomalyType.SUBMISSION_UNCERTAIN,
                message="Submission outcome was uncertain and requires query-before-retry handling.",
                correlation_id=request_record.correlation_id,
                trigger_reconciliation=True,
            )
