"""Deterministic MVP risk evaluation service."""
from __future__ import annotations

from datetime import timedelta
from decimal import Decimal, ROUND_DOWN
from math import floor

from platform_core.domain.reconciliation import ReconciliationSeverity
from platform_core.domain.risk import (
    DependencyHealth,
    DrawdownBand,
    KillSwitchState,
    MvpRiskPolicy,
    RiskDecision,
    RiskDecisionType,
    RiskDependencySnapshot,
    RiskReasonCode,
    RiskTradeIntent,
)
from platform_core.infrastructure.db.models import PortfolioSnapshot, ReconciliationHealth

ZERO = Decimal("0")


class RiskEvaluationService:
    def evaluate(
        self,
        *,
        intent: RiskTradeIntent,
        policy: MvpRiskPolicy,
        dependency_state: RiskDependencySnapshot,
        portfolio_snapshot: PortfolioSnapshot | None,
        reconciliation_health: ReconciliationHealth | None = None,
    ) -> RiskDecision:
        structural_failure = self._check_trade_structure(intent, policy, dependency_state.drawdown_band)
        if structural_failure is not None:
            return structural_failure

        platform_failure = self._check_platform_state(dependency_state, policy)
        if platform_failure is not None:
            return platform_failure

        kill_failure = self._check_kill_switch(dependency_state, policy)
        if kill_failure is not None:
            return kill_failure

        snapshot_failure = self._check_snapshot_state(
            dependency_state=dependency_state,
            portfolio_snapshot=portfolio_snapshot,
            policy=policy,
        )
        if snapshot_failure is not None:
            return snapshot_failure

        assert portfolio_snapshot is not None

        reconciliation_failure = self._check_reconciliation_state(
            dependency_state=dependency_state,
            portfolio_snapshot=portfolio_snapshot,
            reconciliation_health=reconciliation_health,
            policy=policy,
        )
        if reconciliation_failure is not None:
            return reconciliation_failure

        confidence_failure = self._check_confidence(intent, policy, dependency_state.drawdown_band)
        if confidence_failure is not None:
            return confidence_failure

        return self._evaluate_sizing(
            intent=intent,
            policy=policy,
            dependency_state=dependency_state,
            portfolio_snapshot=portfolio_snapshot,
        )

    def _check_trade_structure(
        self,
        intent: RiskTradeIntent,
        policy: MvpRiskPolicy,
        drawdown_band: DrawdownBand,
    ) -> RiskDecision | None:
        if policy.stop_loss_required and intent.stop_loss_price is None:
            return self._reject(
                policy=policy,
                drawdown_band=drawdown_band,
                reason_codes=(RiskReasonCode.RISK_STOP_LOSS_MISSING,),
            )
        if intent.intended_entry_price is None:
            return self._reject(
                policy=policy,
                drawdown_band=drawdown_band,
                reason_codes=(RiskReasonCode.RISK_ENTRY_PRICE_MISSING,),
            )
        if intent.proposed_quantity <= ZERO:
            return self._reject(
                policy=policy,
                drawdown_band=drawdown_band,
                reason_codes=(RiskReasonCode.RISK_PROPOSED_QUANTITY_INVALID,),
            )

        unit_risk = self._compute_unit_risk(intent)
        if unit_risk is None or unit_risk <= ZERO:
            return self._reject(
                policy=policy,
                drawdown_band=drawdown_band,
                reason_codes=(RiskReasonCode.RISK_STOP_LOSS_INVALID,),
            )
        return None

    def _check_platform_state(
        self,
        dependency_state: RiskDependencySnapshot,
        policy: MvpRiskPolicy,
    ) -> RiskDecision | None:
        if dependency_state.platform_state not in policy.allowed_live_states:
            return self._block_platform_state(
                policy=policy,
                drawdown_band=dependency_state.drawdown_band,
                reason_codes=(RiskReasonCode.RISK_PLATFORM_STATE_BLOCKED,),
            )
        return None

    def _check_kill_switch(
        self,
        dependency_state: RiskDependencySnapshot,
        policy: MvpRiskPolicy,
    ) -> RiskDecision | None:
        if dependency_state.kill_switch_state == KillSwitchState.ACTIVE:
            return RiskDecision(
                decision_type=RiskDecisionType.BLOCK_KILL_SWITCH,
                approved_quantity=ZERO,
                reason_codes=(RiskReasonCode.RISK_KILL_SWITCH_ACTIVE,),
                policy_version=policy.policy_version,
                drawdown_band=dependency_state.drawdown_band,
            )
        return None

    def _check_snapshot_state(
        self,
        *,
        dependency_state: RiskDependencySnapshot,
        portfolio_snapshot: PortfolioSnapshot | None,
        policy: MvpRiskPolicy,
    ) -> RiskDecision | None:
        if portfolio_snapshot is None:
            return self._block_platform_state(
                policy=policy,
                drawdown_band=dependency_state.drawdown_band,
                reason_codes=(
                    RiskReasonCode.RISK_PORTFOLIO_SNAPSHOT_MISSING,
                    RiskReasonCode.RISK_FAIL_CLOSED,
                ),
            )

        snapshot_age = dependency_state.evaluated_at - portfolio_snapshot.captured_at
        if snapshot_age > timedelta(seconds=policy.portfolio_snapshot_max_staleness_seconds):
            return self._block_platform_state(
                policy=policy,
                drawdown_band=dependency_state.drawdown_band,
                reason_codes=(
                    RiskReasonCode.RISK_PORTFOLIO_SNAPSHOT_STALE,
                    RiskReasonCode.RISK_FAIL_CLOSED,
                ),
            )

        if dependency_state.dependency_health in {DependencyHealth.CRITICAL, DependencyHealth.UNKNOWN}:
            return self._block_platform_state(
                policy=policy,
                drawdown_band=dependency_state.drawdown_band,
                reason_codes=(RiskReasonCode.RISK_FAIL_CLOSED,),
            )
        return None

    def _check_reconciliation_state(
        self,
        *,
        dependency_state: RiskDependencySnapshot,
        portfolio_snapshot: PortfolioSnapshot,
        reconciliation_health: ReconciliationHealth | None,
        policy: MvpRiskPolicy,
    ) -> RiskDecision | None:
        effective_severity = ReconciliationSeverity(portfolio_snapshot.reconciliation_health_severity)

        if reconciliation_health is not None:
            health_age = dependency_state.evaluated_at - reconciliation_health.updated_at
            if health_age > timedelta(seconds=policy.reconciliation_health_max_staleness_seconds):
                return self._block_platform_state(
                    policy=policy,
                    drawdown_band=dependency_state.drawdown_band,
                    reason_codes=(
                        RiskReasonCode.RISK_RECONCILIATION_HEALTH_STALE,
                        RiskReasonCode.RISK_FAIL_CLOSED,
                    ),
                )
            effective_severity = ReconciliationSeverity(reconciliation_health.current_severity)

        if effective_severity in policy.block_on_reconciliation_severities:
            return self._block_platform_state(
                policy=policy,
                drawdown_band=dependency_state.drawdown_band,
                reason_codes=(RiskReasonCode.RISK_RECONCILIATION_BLOCKING,),
            )
        return None

    def _check_confidence(
        self,
        intent: RiskTradeIntent,
        policy: MvpRiskPolicy,
        drawdown_band: DrawdownBand,
    ) -> RiskDecision | None:
        if intent.confidence_score < policy.confidence_min:
            return self._reject(
                policy=policy,
                drawdown_band=drawdown_band,
                reason_codes=(RiskReasonCode.RISK_CONFIDENCE_TOO_LOW,),
            )
        return None

    def _evaluate_sizing(
        self,
        *,
        intent: RiskTradeIntent,
        policy: MvpRiskPolicy,
        dependency_state: RiskDependencySnapshot,
        portfolio_snapshot: PortfolioSnapshot,
    ) -> RiskDecision:
        unit_risk = self._compute_unit_risk(intent)
        if unit_risk is None or unit_risk <= ZERO:
            return self._reject(
                policy=policy,
                drawdown_band=dependency_state.drawdown_band,
                reason_codes=(RiskReasonCode.RISK_STOP_LOSS_INVALID,),
            )

        base_allowed_risk_amount = Decimal(portfolio_snapshot.equity) * policy.max_risk_per_trade_pct
        drawdown_multiplier = self._drawdown_band_multiplier(policy, dependency_state.drawdown_band)
        allowed_risk_amount = base_allowed_risk_amount * drawdown_multiplier
        proposed_risk_amount = intent.proposed_quantity * unit_risk

        if proposed_risk_amount <= allowed_risk_amount:
            if intent.proposed_quantity < policy.min_executable_quantity:
                return self._reject(
                    policy=policy,
                    drawdown_band=dependency_state.drawdown_band,
                    reason_codes=(RiskReasonCode.RISK_APPROVED_SIZE_BELOW_MIN_EXECUTABLE,),
                )
            if drawdown_multiplier < Decimal("1"):
                return RiskDecision(
                    decision_type=RiskDecisionType.APPROVE_RESIZED,
                    approved_quantity=intent.proposed_quantity,
                    reason_codes=(RiskReasonCode.RISK_DRAWDOWN_BAND_RESIZE,),
                    policy_version=policy.policy_version,
                    drawdown_band=dependency_state.drawdown_band,
                )
            return RiskDecision(
                decision_type=RiskDecisionType.APPROVE,
                approved_quantity=intent.proposed_quantity,
                reason_codes=(),
                policy_version=policy.policy_version,
                drawdown_band=dependency_state.drawdown_band,
            )

        if not policy.auto_resize_enabled:
            return self._reject(
                policy=policy,
                drawdown_band=dependency_state.drawdown_band,
                reason_codes=(RiskReasonCode.RISK_PER_TRADE_EXCEEDED,),
            )

        raw_size = allowed_risk_amount / unit_risk
        resized_quantity = self._round_down_to_step(raw_size, policy.quantity_step)

        if resized_quantity < policy.min_executable_quantity or resized_quantity <= ZERO:
            return self._reject(
                policy=policy,
                drawdown_band=dependency_state.drawdown_band,
                reason_codes=(
                    RiskReasonCode.RISK_PER_TRADE_EXCEEDED,
                    RiskReasonCode.RISK_APPROVED_SIZE_BELOW_MIN_EXECUTABLE,
                ),
            )

        reason_codes = [RiskReasonCode.RISK_PER_TRADE_EXCEEDED]
        if drawdown_multiplier < Decimal("1"):
            reason_codes.append(RiskReasonCode.RISK_DRAWDOWN_BAND_RESIZE)

        return RiskDecision(
            decision_type=RiskDecisionType.APPROVE_RESIZED,
            approved_quantity=resized_quantity,
            reason_codes=tuple(reason_codes),
            policy_version=policy.policy_version,
            drawdown_band=dependency_state.drawdown_band,
        )

    def _compute_unit_risk(self, intent: RiskTradeIntent) -> Decimal | None:
        if intent.intended_entry_price is None or intent.stop_loss_price is None:
            return None
        if intent.side == intent.side.BUY:
            return intent.intended_entry_price - intent.stop_loss_price
        return intent.stop_loss_price - intent.intended_entry_price

    def _drawdown_band_multiplier(self, policy: MvpRiskPolicy, band: DrawdownBand) -> Decimal:
        if band == DrawdownBand.DEFENSIVE:
            return policy.defensive_band_risk_multiplier
        if band == DrawdownBand.SEVERE:
            return policy.severe_band_risk_multiplier
        return Decimal("1")

    def _round_down_to_step(self, value: Decimal, step: Decimal) -> Decimal:
        if step <= ZERO:
            raise ValueError("Quantity step must be positive.")
        steps = floor(value / step)
        return (Decimal(steps) * step).quantize(step, rounding=ROUND_DOWN)

    def _reject(
        self,
        *,
        policy: MvpRiskPolicy,
        drawdown_band: DrawdownBand,
        reason_codes: tuple[RiskReasonCode, ...],
    ) -> RiskDecision:
        return RiskDecision(
            decision_type=RiskDecisionType.REJECT,
            approved_quantity=ZERO,
            reason_codes=reason_codes,
            policy_version=policy.policy_version,
            drawdown_band=drawdown_band,
        )

    def _block_platform_state(
        self,
        *,
        policy: MvpRiskPolicy,
        drawdown_band: DrawdownBand,
        reason_codes: tuple[RiskReasonCode, ...],
    ) -> RiskDecision:
        return RiskDecision(
            decision_type=RiskDecisionType.BLOCK_PLATFORM_STATE,
            approved_quantity=ZERO,
            reason_codes=reason_codes,
            policy_version=policy.policy_version,
            drawdown_band=drawdown_band,
        )
