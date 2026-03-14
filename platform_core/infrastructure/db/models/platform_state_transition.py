from __future__ import annotations
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.infrastructure.db.base import Base
class PlatformStateTransition(Base):
    __tablename__='platform_state_transitions'
    id: Mapped[int] = mapped_column(primary_key=True)
    transition_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    from_state: Mapped[str] = mapped_column(String(64), nullable=False)
    to_state: Mapped[str] = mapped_column(String(64), nullable=False)
    requested_by_user_id: Mapped[int|None] = mapped_column(ForeignKey('users.id'), nullable=True)
    reason_code: Mapped[str] = mapped_column(String(128), nullable=False)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    committed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
