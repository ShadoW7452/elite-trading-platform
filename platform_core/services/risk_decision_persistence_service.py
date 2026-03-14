"""Minimal persistence helper for risk decisions."""
from __future__ import annotations
import json
from sqlalchemy.orm import Session
from platform_core.domain.risk import RiskDecision
from platform_core.infrastructure.db.models import RiskDecisionRecord
from platform_core.shared import new_id
class RiskDecisionPersistenceService:
    def persist(self, db: Session, *, decision: RiskDecision, trade_intent_id: str, account_id: str, symbol: str, platform_state: str, correlation_id: str) -> RiskDecisionRecord:
        record = RiskDecisionRecord(decision_id=new_id(), trade_intent_id=trade_intent_id, account_id=account_id, symbol=symbol, decision_type=decision.decision_type, approved_quantity=decision.approved_quantity, reason_codes_json=json.dumps([reason.value for reason in decision.reason_codes]), policy_version=decision.policy_version, drawdown_band=decision.drawdown_band, platform_state=platform_state, correlation_id=correlation_id)
        db.add(record); db.flush(); return record
