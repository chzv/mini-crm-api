# app/repositories/contact_repo.py
from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional

from sqlalchemy import Select, and_, select
from sqlalchemy.orm import Session

from app.models.contact import Contact, ContactStatus


class ContactRepository:
    # -------- Create / Read --------
    @staticmethod
    def create(
        db: Session,
        *,
        lead_id: int,
        source_id: int,
        operator_id: Optional[int] = None,
        payload: Optional[dict] = None,
        status: ContactStatus = ContactStatus.open,
    ) -> Contact:
        contact = Contact(
            lead_id=lead_id,
            source_id=source_id,
            operator_id=operator_id,
            payload=payload,
            status=status,
        )
        db.add(contact)
        db.flush()
        return contact

    @staticmethod
    def get_by_id(db: Session, contact_id: int) -> Optional[Contact]:
        return db.get(Contact, contact_id)

    @staticmethod
    def list_by_lead(
        db: Session, lead_id: int, *, status: Optional[ContactStatus] = None
    ) -> List[Contact]:
        stmt: Select[Contact] = select(Contact).where(Contact.lead_id == lead_id)
        if status is not None:
            stmt = stmt.where(Contact.status == status)
        stmt = stmt.order_by(Contact.created_at.desc())
        return list(db.execute(stmt).scalars().all())

    @staticmethod
    def list_by_operator(
        db: Session, operator_id: int, *, status: Optional[ContactStatus] = None
    ) -> List[Contact]:
        stmt: Select[Contact] = select(Contact).where(Contact.operator_id == operator_id)
        if status is not None:
            stmt = stmt.where(Contact.status == status)
        stmt = stmt.order_by(Contact.created_at.desc())
        return list(db.execute(stmt).scalars().all())

    # -------- Counters --------
    @staticmethod
    def count_open_by_operator(db: Session, operator_id: int) -> int:
        stmt = select(Contact).where(
            Contact.operator_id == operator_id, Contact.status == ContactStatus.open
        )
        return len(db.execute(stmt).scalars().all())

    # -------- Status management --------
    @staticmethod
    def set_status(
        db: Session, contact_id: int, new_status: ContactStatus
    ) -> Optional[Contact]:
        contact = db.get(Contact, contact_id)
        if not contact:
            return None

        contact.status = new_status
        if new_status == ContactStatus.closed:
            contact.closed_at = datetime.now(timezone.utc)
        else:
            contact.closed_at = None

        db.flush()
        return contact
