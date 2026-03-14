"""Reconciliation correction ORM model."""
from __future__ import annotations
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from platform_core.infrastructure.db.base import Base
class ReconciliationCorrection(Base):
    __tablename__ = "reconciliation_corrections"
    id: Mapped[int] = mapped_column(primary_key=True)
    correction_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    reconciliation_run_fk: Mapped[int] = mapped_column(ForeignKey("reconciliation_runs.id", ondelete="CASCADE"), index=True)
    finding_fk: Mapped[int | None] = mapped_column(ForeignKey("reconciliation_findings.id"), nullable=True)
    correction_type: Mapped[str] = mapped_column(String(64), nullable=False)
    payload_json: Mapped[str] = mapped_column(Text, nullable=False)
    approved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    run = relationship("ReconciliationRun", back_populates="corrections")
