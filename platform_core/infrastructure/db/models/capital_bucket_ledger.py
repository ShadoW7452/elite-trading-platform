"""Capital bucket ledger ORM model."""
from __future__ import annotations
from datetime import datetime
from decimal import Decimal
from sqlalchemy import DateTime, Enum, ForeignKey, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column
from platform_core.domain.portfolio import CapitalBucket, LedgerDirection
from platform_core.infrastructure.db.base import Base
class CapitalBucketLedger(Base):
    __tablename__ = "capital_bucket_ledger"
    id: Mapped[int] = mapped_column(primary_key=True)
    entry_id: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    account_id: Mapped[str] = mapped_column(String(64), index=True)
    bucket: Mapped[CapitalBucket] = mapped_column(Enum(CapitalBucket), nullable=False)
    direction: Mapped[LedgerDirection] = mapped_column(Enum(LedgerDirection), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(20, 8), nullable=False)
    source_action: Mapped[str] = mapped_column(String(64), nullable=False)
    approved_by_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    correlation_id: Mapped[str] = mapped_column(String(64), index=True)
    effective_time: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
