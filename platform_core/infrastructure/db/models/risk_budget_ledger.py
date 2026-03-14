"""Risk budget ledger ORM model."""
from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.domain.portfolio import CapitalBucket, LedgerDirection, RiskBudgetStatus
from platform_core.infrastructure.db.base import Base
class RiskBudgetLedger(Base):
    __tablename__ = "risk_budget_ledger"
    id: Mapped[int] = mapped_column(primary_key=True)
    entry_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    strategy_id: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
    bucket: Mapped[CapitalBucket] = mapped_column(Enum(CapitalBucket), nullable=False)
    status: Mapped[RiskBudgetStatus] = mapped_column(Enum(RiskBudgetStatus), nullable=False)
    direction: Mapped[LedgerDirection] = mapped_column(Enum(LedgerDirection), nullable=False)
    risk_amount: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    source_risk_decision_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    source_order_fk: Mapped[int | None] = mapped_column(ForeignKey("orders.id"), nullable=True)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
