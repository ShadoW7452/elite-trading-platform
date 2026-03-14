"""Reconciliation run ORM model."""
from __future__ import annotations
from datetime import datetime
from sqlalchemy import DateTime, Enum, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from platform_core.domain.reconciliation import ReconciliationRunStatus, ReconciliationRunType
from platform_core.infrastructure.db.base import Base
class ReconciliationRun(Base):
    __tablename__ = "reconciliation_runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    run_type: Mapped[ReconciliationRunType] = mapped_column(Enum(ReconciliationRunType), nullable=False)
    status: Mapped[ReconciliationRunStatus] = mapped_column(Enum(ReconciliationRunStatus), default=ReconciliationRunStatus.STARTED, nullable=False)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    findings = relationship("ReconciliationFinding", back_populates="run")
    corrections = relationship("ReconciliationCorrection", back_populates="run")
