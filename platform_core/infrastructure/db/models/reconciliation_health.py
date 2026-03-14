"""Reconciliation health ORM model."""
from __future__ import annotations
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Enum, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.domain.reconciliation import ReconciliationScope, ReconciliationSeverity
from platform_core.infrastructure.db.base import Base
class ReconciliationHealth(Base):
    __tablename__ = "reconciliation_health"
    __table_args__ = (UniqueConstraint("account_id", "scope", "scope_key", name="uq_reconciliation_health_scope"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    scope: Mapped[ReconciliationScope] = mapped_column(Enum(ReconciliationScope), nullable=False)
    scope_key: Mapped[str] = mapped_column(String(128), nullable=False)
    current_severity: Mapped[ReconciliationSeverity] = mapped_column(Enum(ReconciliationSeverity), default=ReconciliationSeverity.INFO, nullable=False)
    blocking: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    last_reason_code: Mapped[str | None] = mapped_column(String(128), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
