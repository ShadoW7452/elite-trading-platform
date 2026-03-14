import json
from sqlalchemy.orm import Session
from platform_core.infrastructure.db.models import AuditEvent
from platform_core.shared import AuditSeverity, new_id
from platform_core.shared.timestamps import utc_now
class AuditService:
    def write_event(self, db: Session, *, event_type: str, severity: AuditSeverity, correlation_id: str, payload: dict[str, object], actor_user_id: int | None = None, causation_id: str | None = None) -> AuditEvent:
        event = AuditEvent(event_id=new_id(), event_type=event_type, severity=severity.value, actor_user_id=actor_user_id, correlation_id=correlation_id, causation_id=causation_id, payload_json=json.dumps(payload, default=str), created_at=utc_now())
        db.add(event); return event
