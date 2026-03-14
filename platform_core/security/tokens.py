from datetime import timedelta
from jose import jwt
from platform_core.config import get_settings
from platform_core.shared import utc_now
def create_access_token(subject: str, expires_delta: timedelta | None = None) -> str:
    settings = get_settings(); expire_at = utc_now() + (expires_delta or timedelta(minutes=settings.access_token_expire_minutes)); return jwt.encode({"sub": subject, "exp": expire_at}, settings.jwt_secret_key.get_secret_value(), algorithm=settings.jwt_algorithm)
