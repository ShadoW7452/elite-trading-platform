from sqlalchemy import select
from sqlalchemy.orm import Session
from platform_core.domain.audit import PLATFORM_STATE_TRANSITION_COMMITTED
from platform_core.domain.platform_state import PlatformStateSnapshot, ensure_transition_allowed
from platform_core.infrastructure.db.models import PlatformStateRecord, PlatformStateTransition
from platform_core.services.audit_service import AuditService
from platform_core.services.outbox_service import OutboxService
from platform_core.shared import AuditSeverity, PlatformState, StateTransitionConflictError, new_id
class PlatformStateService:
    def __init__(self, audit_service: AuditService, outbox_service: OutboxService) -> None:
        self._audit = audit_service; self._outbox = outbox_service
    def bootstrap_if_missing(self, db: Session) -> PlatformStateSnapshot:
        record = db.scalar(select(PlatformStateRecord).limit(1))
        if record is None:
            record = PlatformStateRecord(state=PlatformState.BOOTSTRAP.value, state_version=1); db.add(record); db.flush()
        return PlatformStateSnapshot(state=PlatformState(record.state), state_version=record.state_version, last_transition_reason=record.last_transition_reason)
    def get_current(self, db: Session) -> PlatformStateSnapshot:
        return self.bootstrap_if_missing(db)
    def commit_transition(self, db: Session, *, target_state: PlatformState, expected_state: PlatformState, expected_version: int, reason_code: str, correlation_id: str, actor_user_id: int | None = None) -> PlatformStateSnapshot:
        record = db.scalar(select(PlatformStateRecord).limit(1).with_for_update())
        if record is None:
            raise RuntimeError('Platform state record is unexpectedly missing.')
        current = PlatformState(record.state)
        if current != expected_state or record.state_version != expected_version:
            raise StateTransitionConflictError('Platform state changed before transition could commit.')
        ensure_transition_allowed(current, target_state)
        transition_id = new_id(); record.state = target_state.value; record.state_version += 1; record.last_transition_reason = reason_code
        db.add(PlatformStateTransition(transition_id=transition_id, from_state=current.value, to_state=target_state.value, requested_by_user_id=actor_user_id, reason_code=reason_code, correlation_id=correlation_id))
        payload={"transition_id":transition_id,"from_state":current.value,"to_state":target_state.value,"reason_code":reason_code,"state_version":record.state_version}
        self._audit.write_event(db,event_type=PLATFORM_STATE_TRANSITION_COMMITTED,severity=AuditSeverity.HIGH,correlation_id=correlation_id,payload=payload,actor_user_id=actor_user_id)
        self._outbox.enqueue(db,event_type=PLATFORM_STATE_TRANSITION_COMMITTED,aggregate_id=transition_id,correlation_id=correlation_id,payload=payload)
        db.flush(); return PlatformStateSnapshot(state=target_state,state_version=record.state_version,last_transition_reason=record.last_transition_reason)
