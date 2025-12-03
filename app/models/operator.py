# app/models/operator.py
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import Boolean, CheckConstraint, DateTime, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Operator(Base):
    __tablename__ = "operators"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True, server_default="1")
    load_limit: Mapped[int] = mapped_column(Integer, nullable=False, default=10, server_default="10")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Связи
    contacts: Mapped[List["Contact"]] = relationship(
        "Contact",
        back_populates="operator",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    source_weights: Mapped[List["SourceOperatorWeight"]] = relationship(
        "SourceOperatorWeight",
        back_populates="operator",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    __table_args__ = (
        CheckConstraint("load_limit >= 0", name="ck_operator_load_limit_nonneg"),
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Operator id={self.id} name={self.name!r} active={self.is_active} limit={self.load_limit}>"
