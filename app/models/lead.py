# app/models/lead.py
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Lead(Base):
    __tablename__ = "leads"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    # Один из идентификаторов может использоваться для дедупликации
    external_key: Mapped[Optional[str]] = mapped_column(String(128), unique=True, nullable=True)
    email:       Mapped[Optional[str]] = mapped_column(String(320), unique=True, nullable=True)  # RFC 5321/5322 upper bound
    phone:       Mapped[Optional[str]] = mapped_column(String(32),  unique=True, nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())

    # Связи
    contacts: Mapped[List["Contact"]] = relationship(
        "Contact",
        back_populates="lead",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:  # pragma: no cover
        ident = self.external_key or self.email or self.phone or "anon"
        return f"<Lead id={self.id} ident={ident!r}>"
