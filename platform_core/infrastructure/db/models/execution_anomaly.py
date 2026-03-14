"""Execution anomaly persistence model."""
from __future__ import annotations
from datetime import datetime
from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.domain.execution import ExecutionAnomalyType
from platform_core.infrastructure.db.base import Base
class ExecutionAnomalyRecord(Base):
    __tablename__ = "execution_anomalies"
    id: Mapped[int] = mapped_column(primary_key=True)
    anomaly_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    approved_intent_id: Mapped[str] = mapped_column(String(64), index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    symbol: Mapped[str] = mapped_column(String(64), index=True)
    anomaly_type: Mapped[ExecutionAnomalyType] = mapped_column(Enum(ExecutionAnomalyType), nullable=False)
    message: Mapped[str] = mapped_column(Text, nullable=False)
    reconciliation_hook_triggered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    reconciliation_run_fk: Mapped[int | None] = mapped_column(ForeignKey("reconciliation_runs.id"), nullable=True)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
