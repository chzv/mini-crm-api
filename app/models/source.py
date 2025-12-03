# app/models/source.py
from __future__ import annotations

from typing import List

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Source(Base):
    __tablename__ = "sources"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, nullable=False)

    # Связи
    source_weights: Mapped[List["SourceOperatorWeight"]] = relationship(
        "SourceOperatorWeight",
        back_populates="source",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    contacts: Mapped[List["Contact"]] = relationship(
        "Contact",
        back_populates="source",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Source id={self.id} name={self.name!r}>"
