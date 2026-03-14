"""Execution adapter contracts."""
from __future__ import annotations

from typing import Protocol

from platform_core.domain.execution import ApprovedExecutionIntent, ExecutionOutcome, OrderQueryResult


class PaperExecutionAdapter(Protocol):
    def submit_order(self, intent: ApprovedExecutionIntent, client_request_id: str) -> ExecutionOutcome:
        ...

    def query_order_by_client_request_id(self, client_request_id: str) -> OrderQueryResult:
        ...


class LiveExecutionAdapter(Protocol):
    def submit_order(self, intent: ApprovedExecutionIntent, client_request_id: str) -> ExecutionOutcome:
        ...

    def query_order_by_client_request_id(self, client_request_id: str) -> OrderQueryResult:
        ...
