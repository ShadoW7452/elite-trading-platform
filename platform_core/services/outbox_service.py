import json
from sqlalchemy.orm import Session
from platform_core.infrastructure.db.models import OutboxEvent
from platform_core.shared import new_id
from platform_core.shared.timestamps import utc_now
class OutboxService:
    def enqueue(self, db: Session, *, event_type: str, aggregate_id: str, correlation_id: str, payload: dict[str, object], causation_id: str | None = None) -> OutboxEvent:
        event = OutboxEvent(event_id=new_id(), event_type=event_type, aggregate_id=aggregate_id, correlation_id=correlation_id, causation_id=causation_id, payload_json=json.dumps(payload, default=str), created_at=utc_now())
        db.add(event); return event
