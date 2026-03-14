from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session
from apps.api.dependencies.auth import get_current_user
from apps.api.dependencies.db import db_session_dependency
from apps.api.schemas.auth import MeResponse, TokenResponse
from platform_core.domain.audit import AUTH_LOGIN_FAILED, AUTH_LOGIN_SUCCEEDED
from platform_core.infrastructure.db.models import User
from platform_core.security.passwords import verify_password
from platform_core.security.tokens import create_access_token
from platform_core.services.audit_service import AuditService
from platform_core.shared import AuditSeverity, new_id
router = APIRouter(prefix='/auth', tags=['auth'])
@router.post('/token', response_model=TokenResponse)
def issue_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(db_session_dependency)) -> TokenResponse:
    correlation_id = new_id(); audit_service = AuditService(); user = db.scalar(select(User).where(User.username == form_data.username))
    if user is None or not verify_password(form_data.password, user.hashed_password):
        audit_service.write_event(db,event_type=AUTH_LOGIN_FAILED,severity=AuditSeverity.WARNING,correlation_id=correlation_id,payload={'username': form_data.username}); db.commit(); raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Invalid credentials')
    token = create_access_token(subject=user.username)
    audit_service.write_event(db,event_type=AUTH_LOGIN_SUCCEEDED,severity=AuditSeverity.INFO,correlation_id=correlation_id,payload={'username': user.username},actor_user_id=user.id); db.commit(); return TokenResponse(access_token=token, token_type='bearer')
@router.get('/me', response_model=MeResponse)
def me(current_user: User = Depends(get_current_user)) -> MeResponse:
    return MeResponse(id=current_user.id, username=current_user.username, email=current_user.email)
