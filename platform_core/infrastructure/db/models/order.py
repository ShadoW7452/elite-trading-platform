"""Order header ORM model."""
from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from platform_core.domain.portfolio import OrderSide, OrderStatus
from platform_core.infrastructure.db.base import Base
class Order(Base):
    __tablename__ = "orders"
    __table_args__ = (
        UniqueConstraint("risk_approved_intent_id", name="uq_orders_risk_approved_intent_id"),
        UniqueConstraint("execution_request_id", name="uq_orders_execution_request_id"),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    strategy_id: Mapped[str | None] = mapped_column(String(64), index=True, nullable=True)
    risk_approved_intent_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    execution_request_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    symbol: Mapped[str] = mapped_column(String(64), index=True)
    side: Mapped[OrderSide] = mapped_column(Enum(OrderSide), nullable=False)
    order_type: Mapped[str] = mapped_column(String(32), nullable=False)
    requested_quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    approved_quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    intended_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8), nullable=True)
    status: Mapped[OrderStatus] = mapped_column(Enum(OrderStatus), default=OrderStatus.CREATED)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    status_updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    fills = relationship("Fill", back_populates="order")
