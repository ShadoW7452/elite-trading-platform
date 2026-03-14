"""Risk decision persistence model."""
from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, Numeric, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.domain.risk import DrawdownBand, RiskDecisionType
from platform_core.infrastructure.db.base import Base
class RiskDecisionRecord(Base):
    __tablename__ = "risk_decisions"
    id: Mapped[int] = mapped_column(primary_key=True)
    decision_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    trade_intent_id: Mapped[str] = mapped_column(String(64), index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    symbol: Mapped[str] = mapped_column(String(64), index=True)
    decision_type: Mapped[RiskDecisionType] = mapped_column(Enum(RiskDecisionType), nullable=False)
    approved_quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    reason_codes_json: Mapped[str] = mapped_column(Text, nullable=False)
    policy_version: Mapped[str] = mapped_column(String(64), nullable=False)
    drawdown_band: Mapped[DrawdownBand] = mapped_column(Enum(DrawdownBand), nullable=False)
    platform_state: Mapped[str] = mapped_column(String(64), nullable=False)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
