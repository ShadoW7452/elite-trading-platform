from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.orm import Session
from apps.api.dependencies.db import db_session_dependency
from platform_core.config import get_settings
from platform_core.infrastructure.db.models import User
oauth2_scheme = OAuth2PasswordBearer(tokenUrl='/api/v1/auth/token')
async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(db_session_dependency)) -> User:
    settings = get_settings()
    exc = HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Could not validate credentials', headers={'WWW-Authenticate':'Bearer'})
    try:
        payload = jwt.decode(token, settings.jwt_secret_key.get_secret_value(), algorithms=[settings.jwt_algorithm])
    except JWTError as e:
        raise exc from e
    username = payload.get('sub')
    if not isinstance(username, str):
        raise exc
    user = db.scalar(select(User).where(User.username == username))
    if user is None or not user.is_active:
        raise exc
    return user
