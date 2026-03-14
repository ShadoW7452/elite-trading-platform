"""Position materialization service."""
from __future__ import annotations
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session
from platform_core.domain.portfolio import OrderSide, PositionSide
from platform_core.infrastructure.db.models import Fill, PositionState, Order
ZERO = Decimal("0")
class PositionUpdateService:
    def apply_fill(self, db: Session, fill: Fill) -> PositionState:
        order = db.scalar(select(Order).where(Order.id == fill.order_fk))
        if order is None:
            raise LookupError(f"Order for fill {fill.fill_id} was not found.")
        position = db.scalar(select(PositionState).where(PositionState.account_id == fill.account_id, PositionState.strategy_id == order.strategy_id, PositionState.symbol == fill.symbol))
        signed_fill_qty = fill.fill_quantity if fill.side == OrderSide.BUY else -fill.fill_quantity
        if position is None:
            position = PositionState(account_id=fill.account_id, strategy_id=order.strategy_id, symbol=fill.symbol, position_side=PositionSide.FLAT, net_quantity=ZERO, average_entry_price=None, gross_notional=ZERO, net_notional=ZERO, last_mark_price=None, last_fill_id=None)
            db.add(position); db.flush()
        old_qty = Decimal(position.net_quantity); new_qty = old_qty + Decimal(signed_fill_qty)
        if old_qty == ZERO:
            if new_qty > ZERO: average_entry, side = Decimal(fill.fill_price), PositionSide.LONG
            elif new_qty < ZERO: average_entry, side = Decimal(fill.fill_price), PositionSide.SHORT
            else: average_entry, side = None, PositionSide.FLAT
        elif old_qty > ZERO:
            if new_qty > ZERO:
                if signed_fill_qty > 0:
                    average_entry = ((old_qty * Decimal(position.average_entry_price or ZERO)) + (Decimal(fill.fill_quantity) * Decimal(fill.fill_price))) / new_qty
                else:
                    average_entry = Decimal(position.average_entry_price or ZERO)
                side = PositionSide.LONG
            elif new_qty == ZERO: average_entry, side = None, PositionSide.FLAT
            else: average_entry, side = Decimal(fill.fill_price), PositionSide.SHORT
        else:
            if new_qty < ZERO:
                if signed_fill_qty < 0:
                    old_abs = abs(old_qty); new_abs = abs(new_qty)
                    average_entry = ((old_abs * Decimal(position.average_entry_price or ZERO)) + (Decimal(fill.fill_quantity) * Decimal(fill.fill_price))) / new_abs
                else:
                    average_entry = Decimal(position.average_entry_price or ZERO)
                side = PositionSide.SHORT
            elif new_qty == ZERO: average_entry, side = None, PositionSide.FLAT
            else: average_entry, side = Decimal(fill.fill_price), PositionSide.LONG
        reference_price = average_entry if average_entry is not None else ZERO
        position.net_quantity = new_qty; position.average_entry_price = average_entry; position.position_side = side
        position.gross_notional = abs(new_qty) * reference_price; position.net_notional = new_qty * reference_price
        if position.last_mark_price is None: position.last_mark_price = Decimal(fill.fill_price)
        position.last_fill_id = fill.fill_id
        db.flush(); return position
