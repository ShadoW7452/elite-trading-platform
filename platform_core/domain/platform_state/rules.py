from collections.abc import Mapping, Set
from platform_core.shared import PlatformState, StateTransitionError
_ALLOWED_TRANSITIONS: Mapping[PlatformState, Set[PlatformState]] = {
    PlatformState.BOOTSTRAP:{PlatformState.STANDBY}, PlatformState.STANDBY:{PlatformState.PAPER_ACTIVE, PlatformState.LIVE_LIMITED}, PlatformState.PAPER_ACTIVE:{PlatformState.STANDBY}, PlatformState.LIVE_LIMITED:{PlatformState.LIVE_NORMAL, PlatformState.LIVE_RESTRICTED, PlatformState.HALT_SOFT}, PlatformState.LIVE_NORMAL:{PlatformState.LIVE_RESTRICTED, PlatformState.HALT_SOFT}, PlatformState.LIVE_RESTRICTED:{PlatformState.LIVE_NORMAL, PlatformState.HALT_SOFT}, PlatformState.HALT_SOFT:{PlatformState.STANDBY, PlatformState.HALT_HARD}, PlatformState.HALT_HARD:{PlatformState.BOOTSTRAP}, PlatformState.DEGRADED_OBSERVE_ONLY:{PlatformState.BOOTSTRAP},
}
def ensure_transition_allowed(current: PlatformState, target: PlatformState) -> None:
    if target not in _ALLOWED_TRANSITIONS.get(current, set()):
        raise StateTransitionError(f'Transition {current.value} -> {target.value} is not allowed.')
