from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from platform_core.infrastructure.db.base import Base
class Role(Base):
    __tablename__='roles'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    description: Mapped[str|None] = mapped_column(String(255), nullable=True)
    role_assignments = relationship('RoleAssignment', back_populates='role', cascade='all, delete-orphan')
