"""Materialized position state ORM model."""
from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.domain.portfolio import PositionSide
from platform_core.infrastructure.db.base import Base
class PositionState(Base):
    __tablename__ = "position_state"
    __table_args__ = (UniqueConstraint("account_id", "strategy_id", "symbol", name="uq_position_state_account_strategy_symbol"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    strategy_id: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
    symbol: Mapped[str] = mapped_column(String(64), index=True)
    position_side: Mapped[PositionSide] = mapped_column(Enum(PositionSide), default=PositionSide.FLAT)
    net_quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), default=Decimal("0"), nullable=False)
    average_entry_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8), nullable=True)
    gross_notional: Mapped[Decimal] = mapped_column(Numeric(20, 8), default=Decimal("0"), nullable=False)
    net_notional: Mapped[Decimal] = mapped_column(Numeric(20, 8), default=Decimal("0"), nullable=False)
    last_mark_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8), nullable=True)
    last_fill_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
