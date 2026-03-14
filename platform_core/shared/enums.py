from __future__ import annotations
from enum import Enum
class Environment(str, Enum):
    DEVELOPMENT = "development"
    TEST = "test"
    STAGING = "staging"
    PRODUCTION = "production"
class PlatformState(str, Enum):
    BOOTSTRAP = "BOOTSTRAP"
    STANDBY = "STANDBY"
    PAPER_ACTIVE = "PAPER_ACTIVE"
    LIVE_LIMITED = "LIVE_LIMITED"
    LIVE_NORMAL = "LIVE_NORMAL"
    LIVE_RESTRICTED = "LIVE_RESTRICTED"
    HALT_SOFT = "HALT_SOFT"
    HALT_HARD = "HALT_HARD"
    DEGRADED_OBSERVE_ONLY = "DEGRADED_OBSERVE_ONLY"
class AuditSeverity(str, Enum):
    INFO = "INFO"
    WARNING = "WARNING"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"
