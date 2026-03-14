"""Portfolio snapshot generation service."""
from __future__ import annotations
from datetime import UTC, datetime, timedelta
from decimal import Decimal
from sqlalchemy import select
from sqlalchemy.orm import Session
from platform_core.domain.portfolio import LedgerDirection
from platform_core.domain.reconciliation import ReconciliationSeverity, severity_rank
from platform_core.infrastructure.db.models import CashLedger, PortfolioSnapshot, PositionState, RealizedPnLLedger, ReconciliationHealth, RiskBudgetLedger, UnrealizedPnLSnapshot
from platform_core.shared import new_id
ZERO = Decimal("0")
class PortfolioSnapshotService:
    def generate(self, db: Session, *, account_id: str) -> PortfolioSnapshot:
        cash_entries = db.scalars(select(CashLedger).where(CashLedger.account_id == account_id)).all()
        cash_available = sum((entry.amount if entry.direction == LedgerDirection.CREDIT else -entry.amount) for entry in cash_entries)
        cash_available = Decimal(cash_available or ZERO)
        risk_budget_entries = db.scalars(select(RiskBudgetLedger).where(RiskBudgetLedger.account_id == account_id)).all()
        risk_reserved = sum((entry.risk_amount if entry.direction == LedgerDirection.DEBIT else -entry.risk_amount) for entry in risk_budget_entries)
        risk_reserved = max(Decimal(risk_reserved or ZERO), ZERO)
        positions = db.scalars(select(PositionState).where(PositionState.account_id == account_id)).all()
        gross_exposure = sum(abs(Decimal(position.gross_notional or ZERO)) for position in positions)
        net_exposure = sum(Decimal(position.net_notional or ZERO) for position in positions)
        long_gross_exposure = sum(abs(Decimal(position.gross_notional or ZERO)) for position in positions if Decimal(position.net_quantity or ZERO) > ZERO)
        short_gross_exposure = sum(abs(Decimal(position.gross_notional or ZERO)) for position in positions if Decimal(position.net_quantity or ZERO) < ZERO)
        open_positions_count = sum(1 for position in positions if Decimal(position.net_quantity or ZERO) != ZERO)
        now = datetime.now(UTC); day_cutoff = now - timedelta(days=1); week_cutoff = now - timedelta(days=7)
        realized_entries = db.scalars(select(RealizedPnLLedger).where(RealizedPnLLedger.account_id == account_id)).all()
        realized_pnl_day = sum(Decimal(entry.net_realized_pnl or ZERO) for entry in realized_entries if entry.created_at is not None and entry.created_at >= day_cutoff)
        realized_pnl_week = sum(Decimal(entry.net_realized_pnl or ZERO) for entry in realized_entries if entry.created_at is not None and entry.created_at >= week_cutoff)
        unrealized_entries = db.scalars(select(UnrealizedPnLSnapshot).where(UnrealizedPnLSnapshot.account_id == account_id)).all()
        unrealized_pnl = sum(Decimal(entry.unrealized_pnl or ZERO) for entry in unrealized_entries)
        health_rows = db.scalars(select(ReconciliationHealth).where(ReconciliationHealth.account_id == account_id)).all()
        if not health_rows: reconciliation_health_severity = ReconciliationSeverity.INFO
        else:
            top_severity = max(health_rows, key=lambda row: severity_rank(ReconciliationSeverity(row.current_severity)))
            reconciliation_health_severity = ReconciliationSeverity(top_severity.current_severity)
        equity = cash_available + unrealized_pnl
        snapshot = PortfolioSnapshot(snapshot_id=new_id(), account_id=account_id, cash_available=cash_available, risk_reserved=risk_reserved, equity=equity, realized_pnl_day=Decimal(realized_pnl_day or ZERO), realized_pnl_week=Decimal(realized_pnl_week or ZERO), unrealized_pnl=Decimal(unrealized_pnl or ZERO), gross_exposure=Decimal(gross_exposure or ZERO), net_exposure=Decimal(net_exposure or ZERO), long_gross_exposure=Decimal(long_gross_exposure or ZERO), short_gross_exposure=Decimal(short_gross_exposure or ZERO), open_positions_count=open_positions_count, reconciliation_health_severity=reconciliation_health_severity)
        db.add(snapshot); db.flush(); return snapshot
