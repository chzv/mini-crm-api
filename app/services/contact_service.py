# app/services/contact_service.py
from __future__ import annotations

from typing import Any, Dict, Optional, Tuple

from sqlalchemy.orm import Session

from app.models.contact import Contact, ContactStatus
from app.repositories.contact_repo import ContactRepository
from app.repositories.lead_repo import LeadRepository
from app.services.allocation import assign_operator


def _coerce_lead_ref(lead_ref: object) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """
    Преобразует lead_ref (DTO или dict) к тройке (external_key, email, phone).
    Ожидаем, что хотя бы одно поле присутствует.
    """
    if lead_ref is None:
        raise ValueError("lead_ref is required")

    # Поддержка pydantic-схемы LeadRef (атрибуты) и обычного dict
    if isinstance(lead_ref, dict):
        external_key = lead_ref.get("external_key")
        email = lead_ref.get("email")
        phone = lead_ref.get("phone")
    else:
        external_key = getattr(lead_ref, "external_key", None)
        email = getattr(lead_ref, "email", None)
        phone = getattr(lead_ref, "phone", None)

    if not (external_key or email or phone):
        raise ValueError("At least one of external_key, email or phone must be provided in lead_ref")

    return external_key, email, phone


def register_contact(
    db: Session,
    *,
    lead_ref: object,
    source_id: int,
    payload: Optional[Dict[str, Any]] = None,
) -> Contact:
    """
    Транзакционный сценарий:
      1) найти/создать лида по external_key/email/phone,
      2) подобрать оператора через assign_operator(source_id),
      3) создать Contact (с оператором или без) и зафиксировать транзакцию.
    Возвращает созданный Contact.
    """
    external_key, email, phone = _coerce_lead_ref(lead_ref)

    # Явная транзакция: при успехе коммит, при ошибке откат.
    with db.begin():
        lead = LeadRepository.find_or_create(
            db, external_key=external_key, email=email, phone=phone
        )

        operator_id = assign_operator(db, source_id)

        contact = ContactRepository.create(
            db,
            lead_id=lead.id,
            source_id=source_id,
            operator_id=operator_id,  # может быть None — это валидно
            payload=payload,
            status=ContactStatus.open,
        )

    # После выхода из контекста транзакция зафиксирована
    return contact


__all__ = ["register_contact"]
