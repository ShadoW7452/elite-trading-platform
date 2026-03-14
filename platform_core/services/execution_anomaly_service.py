"""Execution anomaly persistence and reconciliation hook helper."""
from __future__ import annotations
from sqlalchemy.orm import Session
from platform_core.domain.execution import ExecutionAnomalyType
from platform_core.domain.reconciliation import ReconciliationRunStatus, ReconciliationRunType, ReconciliationScope, ReconciliationSeverity
from platform_core.infrastructure.db.models import ExecutionAnomalyRecord, ReconciliationRun
from platform_core.services.reconciliation_recording_service import ReconciliationRecordingService
from platform_core.shared import new_id
class ExecutionAnomalyService:
    def __init__(self, reconciliation_recording_service: ReconciliationRecordingService | None = None) -> None:
        self._reconciliation_recording_service = reconciliation_recording_service or ReconciliationRecordingService()
    def record_anomaly(self, db: Session, *, approved_intent_id: str, account_id: str, symbol: str, anomaly_type: ExecutionAnomalyType, message: str, correlation_id: str, trigger_reconciliation: bool = False) -> ExecutionAnomalyRecord:
        reconciliation_run_fk: int | None = None
        if trigger_reconciliation:
            run = ReconciliationRun(run_id=new_id(), account_id=account_id, run_type=ReconciliationRunType.POST_INCIDENT, status=ReconciliationRunStatus.STARTED, correlation_id=correlation_id)
            db.add(run); db.flush(); reconciliation_run_fk = run.id
            self._reconciliation_recording_service.record_finding(db, run_id=run.run_id, severity=ReconciliationSeverity.HIGH, scope=ReconciliationScope.ACCOUNT, scope_key=account_id, code=anomaly_type.value, message=message)
        record = ExecutionAnomalyRecord(anomaly_id=new_id(), approved_intent_id=approved_intent_id, account_id=account_id, symbol=symbol, anomaly_type=anomaly_type, message=message, reconciliation_hook_triggered=trigger_reconciliation, reconciliation_run_fk=reconciliation_run_fk, correlation_id=correlation_id)
        db.add(record); db.flush(); return record
