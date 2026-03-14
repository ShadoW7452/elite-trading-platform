"""Current-state execution order header."""
from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, Numeric, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.domain.execution import ExecutionOrderSide, OrderLifecycleState
from platform_core.infrastructure.db.base import Base
class ExecutionOrderRecord(Base):
    __tablename__ = "execution_orders"
    __table_args__ = (UniqueConstraint("approved_intent_id", name="uq_execution_orders_approved_intent_id"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    approved_intent_id: Mapped[str] = mapped_column(String(64), index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    symbol: Mapped[str] = mapped_column(String(64), index=True)
    side: Mapped[ExecutionOrderSide] = mapped_column(Enum(ExecutionOrderSide), nullable=False)
    order_type: Mapped[str] = mapped_column(String(32), nullable=False)
    approved_quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    filled_quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), default=Decimal("0"), nullable=False)
    remaining_open_quantity: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    intended_price: Mapped[Decimal | None] = mapped_column(Numeric(20, 8), nullable=True)
    external_order_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    lifecycle_state: Mapped[OrderLifecycleState] = mapped_column(Enum(OrderLifecycleState), nullable=False)
    is_protective_order: Mapped[bool] = mapped_column(default=False, nullable=False)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
