"""Realized PnL ledger ORM model."""
from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.infrastructure.db.base import Base
class RealizedPnLLedger(Base):
    __tablename__ = "realized_pnl_ledger"
    id: Mapped[int] = mapped_column(primary_key=True)
    entry_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    strategy_id: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
    symbol: Mapped[str] = mapped_column(String(64), index=True)
    closing_fill_fk: Mapped[int | None] = mapped_column(ForeignKey("fills.id"), nullable=True)
    matched_open_lot_reference: Mapped[str | None] = mapped_column(String(128), nullable=True)
    gross_realized_pnl: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    allocated_fees: Mapped[Decimal] = mapped_column(Numeric(20, 8), default=Decimal("0"), nullable=False)
    net_realized_pnl: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
