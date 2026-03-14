"""Reconciliation finding ORM model."""
from __future__ import annotations
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from platform_core.domain.reconciliation import ReconciliationScope, ReconciliationSeverity
from platform_core.infrastructure.db.base import Base
class ReconciliationFinding(Base):
    __tablename__ = "reconciliation_findings"
    id: Mapped[int] = mapped_column(primary_key=True)
    finding_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    reconciliation_run_fk: Mapped[int] = mapped_column(ForeignKey("reconciliation_runs.id", ondelete="CASCADE"), index=True)
    severity: Mapped[ReconciliationSeverity] = mapped_column(Enum(ReconciliationSeverity), nullable=False)
    scope: Mapped[ReconciliationScope] = mapped_column(Enum(ReconciliationScope), nullable=False)
    scope_key: Mapped[str] = mapped_column(String(128), nullable=False)
    code: Mapped[str] = mapped_column(String(128), index=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    blocking: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    run = relationship("ReconciliationRun", back_populates="findings")
