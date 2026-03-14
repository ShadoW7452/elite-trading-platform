"""Portfolio snapshot ORM model."""
from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.domain.reconciliation import ReconciliationSeverity
from platform_core.infrastructure.db.base import Base
class PortfolioSnapshot(Base):
    __tablename__ = "portfolio_snapshots"
    id: Mapped[int] = mapped_column(primary_key=True)
    snapshot_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    captured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    cash_available: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    risk_reserved: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    equity: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    realized_pnl_day: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    realized_pnl_week: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    unrealized_pnl: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    gross_exposure: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    net_exposure: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    long_gross_exposure: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    short_gross_exposure: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    open_positions_count: Mapped[int] = mapped_column(nullable=False)
    reconciliation_health_severity: Mapped[ReconciliationSeverity] = mapped_column(Enum(ReconciliationSeverity), nullable=False)
