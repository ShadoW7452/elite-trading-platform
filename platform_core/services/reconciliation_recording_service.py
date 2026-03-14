"""Reconciliation finding recording service."""
from __future__ import annotations
from sqlalchemy import select
from sqlalchemy.orm import Session
from platform_core.domain.reconciliation import ReconciliationScope, ReconciliationSeverity, severity_rank
from platform_core.infrastructure.db.models import ReconciliationFinding, ReconciliationHealth, ReconciliationRun
from platform_core.shared import new_id
class ReconciliationRecordingService:
    def record_finding(self, db: Session, *, run_id: str, severity: ReconciliationSeverity, scope: ReconciliationScope, scope_key: str, code: str, message: str) -> ReconciliationFinding:
        run = db.scalar(select(ReconciliationRun).where(ReconciliationRun.run_id == run_id))
        if run is None: raise LookupError(f"Reconciliation run {run_id} not found.")
        blocking = severity in {ReconciliationSeverity.HIGH, ReconciliationSeverity.CRITICAL}
        finding = ReconciliationFinding(finding_id=new_id(), reconciliation_run_fk=run.id, severity=severity, scope=scope, scope_key=scope_key, code=code, message=message, blocking=blocking)
        db.add(finding); db.flush()
        health = db.scalar(select(ReconciliationHealth).where(ReconciliationHealth.account_id == run.account_id, ReconciliationHealth.scope == scope, ReconciliationHealth.scope_key == scope_key))
        if health is None:
            health = ReconciliationHealth(account_id=run.account_id, scope=scope, scope_key=scope_key, current_severity=severity, blocking=blocking, last_reason_code=code)
            db.add(health)
        else:
            current_rank = severity_rank(ReconciliationSeverity(health.current_severity)); new_rank = severity_rank(severity)
            if new_rank >= current_rank:
                health.current_severity = severity; health.blocking = blocking; health.last_reason_code = code
        db.flush(); return finding
