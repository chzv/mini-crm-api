# app/api/routers/contacts.py
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.contact import Contact as ContactModel, ContactStatus as ModelStatus
from app.models.lead import Lead
from app.repositories.contact_repo import ContactRepository
from app.schemas.contact import ContactCreate, ContactRead, ContactUpdate
from app.schemas.common import ContactStatus as SchemaStatus
from app.services.allocation import assign_operator
from app.services.contact_service import register_contact

router = APIRouter(prefix="/contacts", tags=["contacts"])


@router.post("", response_model=ContactRead, status_code=status.HTTP_201_CREATED)
def create_contact(payload: ContactCreate, db: Session = Depends(get_db)) -> ContactModel:
    """
    Регистрация нового обращения.
    Поддерживает два сценария:
     - передан lead_id: ищем лида и создаём Contact;
     - передан lead_ref: используем сервис register_contact (поиск/создание лида внутри).
    """
    if payload.lead_id is not None:
        lead = db.get(Lead, payload.lead_id)
        if not lead:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
        operator_id = payload.operator_id
        if operator_id is None:
            operator_id = assign_operator(db, payload.source_id)

        with db.begin():
            contact = ContactRepository.create(
                db,
                lead_id=lead.id,
                source_id=payload.source_id,
                operator_id=operator_id,
                payload=payload.payload,
                status=ModelStatus(payload.status.value),
            )
        db.refresh(contact)
        return contact

    # Иначе — путь через lead_ref (end-to-end сценарий)
    contact = register_contact(
        db,
        lead_ref=payload.lead_ref,  # type: ignore[arg-type]
        source_id=payload.source_id,
        payload=payload.payload,
    )
    db.refresh(contact)
    return contact


@router.get("", response_model=List[ContactRead])
def list_contacts(
    db: Session = Depends(get_db),
    lead_id: Optional[int] = None,
    operator_id: Optional[int] = None,
    status: Optional[SchemaStatus] = Query(default=None),
) -> List[ContactModel]:
    """
    Универсальный список: по lead_id, по operator_id, или общий.
    Для фильтра status используются значения: open | closed.
    """
    if lead_id is not None:
        st = ModelStatus(status.value) if status is not None else None
        return ContactRepository.list_by_lead(db, lead_id, status=st)
    if operator_id is not None:
        st = ModelStatus(status.value) if status is not None else None
        return ContactRepository.list_by_operator(db, operator_id, status=st)

    # Без фильтров: вернём последние 100 обращений
    return (
        db.query(ContactModel)
        .order_by(ContactModel.created_at.desc())
        .limit(100)
        .all()
    )


@router.get("/{contact_id}", response_model=ContactRead)
def get_contact(contact_id: int, db: Session = Depends(get_db)) -> ContactModel:
    contact = ContactRepository.get_by_id(db, contact_id)
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")
    return contact


@router.patch("/{contact_id}", response_model=ContactRead)
def update_contact(contact_id: int, payload: ContactUpdate, db: Session = Depends(get_db)) -> ContactModel:
    contact = ContactRepository.get_by_id(db, contact_id)
    if not contact:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Contact not found")

    if payload.status is not None and payload.status.value != contact.status.value:
        # Используем доменный метод репозитория для установки статуса (управляет closed_at)
        ContactRepository.set_status(db, contact_id, ModelStatus(payload.status.value))
        db.commit()
        db.refresh(contact)

    if payload.operator_id is not None and payload.operator_id != contact.operator_id:
        contact.operator_id = payload.operator_id
    if payload.payload is not None:
        contact.payload = payload.payload

    db.commit()
    db.refresh(contact)
    return contact
