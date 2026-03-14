import pytest
from platform_core.infrastructure.db import SessionLocal
from platform_core.infrastructure.db.models import AuditEvent, OutboxEvent, PlatformStateRecord, PlatformStateTransition
from platform_core.services.audit_service import AuditService
from platform_core.services.outbox_service import OutboxService
from platform_core.services.platform_state_service import PlatformStateService
from platform_core.shared import PlatformState, StateTransitionConflictError

def test_bootstrap_creates_initial_state() -> None:
    with SessionLocal() as db:
        service = PlatformStateService(AuditService(), OutboxService()); snapshot = service.bootstrap_if_missing(db); assert snapshot.state == PlatformState.BOOTSTRAP; assert snapshot.state_version == 1

def test_valid_transition_commits() -> None:
    with SessionLocal() as db:
        service = PlatformStateService(AuditService(), OutboxService()); current = service.bootstrap_if_missing(db); snapshot = service.commit_transition(db, target_state=PlatformState.STANDBY, expected_state=current.state, expected_version=current.state_version, reason_code='startup_completed', correlation_id='corr-1'); db.commit(); assert snapshot.state == PlatformState.STANDBY; assert snapshot.state_version == 2

def test_transition_conflict_raises_dedicated_exception() -> None:
    with SessionLocal() as db:
        service = PlatformStateService(AuditService(), OutboxService()); current = service.bootstrap_if_missing(db)
        with pytest.raises(StateTransitionConflictError):
            service.commit_transition(db, target_state=PlatformState.STANDBY, expected_state=current.state, expected_version=current.state_version + 1, reason_code='stale_compare_and_swap', correlation_id='corr-3')
