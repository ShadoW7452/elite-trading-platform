"""Fill posting service."""
from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session
from platform_core.domain.portfolio import OrderSide, OrderStatus
from platform_core.infrastructure.db.models import Fill, Order
from platform_core.services.position_update_service import PositionUpdateService
from platform_core.shared import new_id
class DuplicateFillError(Exception):
    pass
@dataclass(frozen=True, slots=True)
class FillPostResult:
    fill: Fill
    created: bool
    deduplication_mode: str
class FillPostingService:
    def __init__(self, position_update_service: PositionUpdateService | None = None) -> None:
        self._position_update_service = position_update_service or PositionUpdateService()
    def post_fill(self, db: Session, *, order_id: str, venue_order_id: str, venue_fill_id: str | None, fill_quantity: Decimal, fill_price: Decimal, fee_amount: Decimal, correlation_id: str, venue_timestamp: datetime | None = None, reject_duplicates: bool = False) -> FillPostResult:
        order = db.scalar(select(Order).where(Order.order_id == order_id))
        if order is None: raise LookupError(f"Order {order_id} not found.")
        existing = None; deduplication_mode = "trusted_venue_fill_id"
        if venue_fill_id is not None:
            existing = db.scalar(select(Fill).where(Fill.venue_order_id == venue_order_id, Fill.venue_fill_id == venue_fill_id))
        else:
            deduplication_mode = "lower_trust_fallback"
            existing = db.scalar(select(Fill).where(Fill.order_fk == order.id, Fill.fill_quantity == fill_quantity, Fill.fill_price == fill_price, Fill.venue_timestamp == venue_timestamp))
        if existing is not None:
            if reject_duplicates: raise DuplicateFillError(f"Duplicate fill detected for venue_order_id={venue_order_id} venue_fill_id={venue_fill_id}")
            return FillPostResult(fill=existing, created=False, deduplication_mode=deduplication_mode)
        fill = Fill(fill_id=new_id(), order_fk=order.id, account_id=order.account_id, symbol=order.symbol, side=OrderSide(order.side), venue_order_id=venue_order_id, venue_fill_id=venue_fill_id, fill_quantity=fill_quantity, fill_price=fill_price, fee_amount=fee_amount, correlation_id=correlation_id, venue_timestamp=venue_timestamp)
        db.add(fill); db.flush(); self._position_update_service.apply_fill(db, fill)
        total_filled_quantity = sum(Decimal(existing_fill.fill_quantity) for existing_fill in order.fills)
        if total_filled_quantity <= Decimal("0"): order.status = OrderStatus.CREATED
        elif total_filled_quantity < Decimal(order.approved_quantity): order.status = OrderStatus.PARTIALLY_FILLED
        else: order.status = OrderStatus.FILLED
        db.flush(); return FillPostResult(fill=fill, created=True, deduplication_mode=deduplication_mode)
