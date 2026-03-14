from dataclasses import dataclass
from platform_core.shared import PlatformState
@dataclass(frozen=True, slots=True)
class PlatformStateSnapshot:
    state: PlatformState
    state_version: int
    last_transition_reason: str | None = None
