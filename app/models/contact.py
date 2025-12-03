# app/models/contact.py
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Index, JSON, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class ContactStatus(str, Enum):
    open = "open"
    closed = "closed"


class Contact(Base):
    __tablename__ = "contacts"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    lead_id: Mapped[int] = mapped_column(
        ForeignKey("leads.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    source_id: Mapped[int] = mapped_column(
        ForeignKey("sources.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    operator_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("operators.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )

    status: Mapped[ContactStatus] = mapped_column(
        SAEnum(ContactStatus, name="contact_status"),
        nullable=False,
        default=ContactStatus.open,
        server_default=ContactStatus.open.value,
    )

    payload: Mapped[Optional[dict]] = mapped_column(JSON().with_variant(JSON, "sqlite"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, server_default=func.now())
    closed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Связи
    lead = relationship("Lead", back_populates="contacts")
    source = relationship("Source", back_populates="contacts")
    operator = relationship("Operator", back_populates="contacts")

    __table_args__ = (
        Index("ix_contacts_status_created_at", "status", "created_at"),
    )

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Contact id={self.id} status={self.status} lead={self.lead_id} src={self.source_id} op={self.operator_id}>"
