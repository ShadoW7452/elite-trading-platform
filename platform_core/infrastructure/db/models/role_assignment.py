from sqlalchemy import ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from platform_core.infrastructure.db.base import Base
class RoleAssignment(Base):
    __tablename__='role_assignments'
    __table_args__=(UniqueConstraint('user_id','role_id', name='uq_role_assignment_user_role'),)
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('users.id', ondelete='CASCADE'), index=True)
    role_id: Mapped[int] = mapped_column(ForeignKey('roles.id', ondelete='CASCADE'), index=True)
    user = relationship('User', back_populates='role_assignments')
    role = relationship('Role', back_populates='role_assignments')
