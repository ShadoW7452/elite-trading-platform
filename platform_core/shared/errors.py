from __future__ import annotations
class PlatformError(Exception):
    pass
class ConfigurationError(PlatformError):
    pass
class StateTransitionError(PlatformError):
    pass
class StateTransitionConflictError(PlatformError):
    pass
class AuthorizationError(PlatformError):
    pass
