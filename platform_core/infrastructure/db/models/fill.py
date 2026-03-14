"""Fill fact ORM model."""
from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from platform_core.domain.portfolio import OrderSide
from platform_core.infrastructure.db.base import Base
class Fill(Base):
    __tablename__ = "fills"
    __table_args__ = (UniqueConstraint("venue_order_id", "venue_fill_id", name="uq_fills_venue_order_fill"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    fill_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    order_fk: Mapped[int] = mapped_column(ForeignKey("orders.id", ondelete="CASCADE"), index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    symbol: Mapped[str] = mapped_column(String(64), index=True)
    side: Mapped[OrderSide] = mapped_column(Enum(OrderSide), nullable=False)
    venue_order_id: Mapped[str] = mapped_column(String(128), index=True)
    venue_fill_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    fill_quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    fill_price: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    fee_amount: Mapped[Decimal] = mapped_column(Numeric(20, 8), default=Decimal("0"), nullable=False)
    fee_currency: Mapped[str] = mapped_column(String(16), default="USD", nullable=False)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    venue_timestamp: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    platform_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    order = relationship("Order", back_populates="fills")
