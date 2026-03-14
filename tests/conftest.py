import os
from collections.abc import Generator
import pytest
from fastapi.testclient import TestClient
os.environ.setdefault('APP_ENV','test')
os.environ.setdefault('DATABASE_URL','sqlite+pysqlite:///./test_platform.db')
os.environ.setdefault('JWT_SECRET_KEY','test-secret-key')
os.environ.setdefault('DOCS_ENABLED','false')
os.environ.setdefault('STRICT_AUDIT_MODE','true')
from apps.api.app import create_app
from platform_core.config import reset_settings_cache
from platform_core.infrastructure.db import Base, SessionLocal, engine
from platform_core.infrastructure.db.models import Role, RoleAssignment, User
from platform_core.security.passwords import hash_password
@pytest.fixture(autouse=True)
def reset_database() -> Generator[None, None, None]:
    reset_settings_cache(); Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine); yield; Base.metadata.drop_all(bind=engine); reset_settings_cache()
@pytest.fixture()
def client() -> Generator[TestClient, None, None]:
    app = create_app()
    with TestClient(app) as test_client:
        yield test_client
@pytest.fixture()
def seeded_user() -> User:
    with SessionLocal() as db:
        admin_role = Role(name='admin', description='Administrator')
        user = User(username='alice', email='alice@example.com', hashed_password=hash_password('correct-horse-batt'), is_active=True)
        db.add_all([admin_role, user]); db.flush(); db.add(RoleAssignment(user_id=user.id, role_id=admin_role.id)); db.commit(); db.refresh(user); return user
