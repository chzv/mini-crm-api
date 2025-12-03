# app/repositories/lead_repo.py
from __future__ import annotations

from typing import Optional

from sqlalchemy import Select, or_, select
from sqlalchemy.orm import Session

from app.models.lead import Lead


class LeadRepository:
    @staticmethod
    def get_by_id(db: Session, lead_id: int) -> Optional[Lead]:
        return db.get(Lead, lead_id)

    @staticmethod
    def get_by_identifiers(
        db: Session,
        *,
        external_key: Optional[str] = None,
        email: Optional[str] = None,
        phone: Optional[str] = None,
    ) -> Optional[Lead]:
        """
        Возвращает лида, если найден по одному из уникальных идентификаторов.
        """
        conditions = []
        if external_key:
            conditions.append(Lead.external_key == external_key)
        if email:
            conditions.append(Lead.email == email)
        if phone:
            conditions.append(Lead.phone == phone)

        if not conditions:
            return None

        stmt: Select[Lead] = select(Lead).where(or_(*conditions)).limit(1)
        return db.execute(stmt).scalars().first()

    @staticmethod
    def find_or_create(
        db: Session,
        *,
        external_key: Optional[str] = None,
        email: Optional[str] = None,
        phone: Optional[str] = None,
    ) -> Lead:
        """
        Ищет лида по любому из уникальных идентификаторов; если нет — создаёт.
        """
        lead = LeadRepository.get_by_identifiers(
            db, external_key=external_key, email=email, phone=phone
        )
        if lead:
            return lead

        lead = Lead(external_key=external_key, email=email, phone=phone)
        db.add(lead)
        db.flush()
        return lead
