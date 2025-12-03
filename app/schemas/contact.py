# app/schemas/contact.py
from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import field_validator, model_validator

from app.schemas.common import ContactStatus, OrmBaseModel
from app.schemas.lead import LeadRef


class ContactBase(OrmBaseModel):
    status: ContactStatus = ContactStatus.open
    payload: Optional[Dict[str, Any]] = None


class ContactCreate(ContactBase):
    source_id: int
    # Один из способов идентификации лида: прямой id или описание (lead_ref)
    lead_id: Optional[int] = None
    lead_ref: Optional[LeadRef] = None
    # Назначение оператора может быть рассчитано сервисом; допускаем явный ввод
    operator_id: Optional[int] = None

    @model_validator(mode="after")
    def _lead_reference_xor(self):
        has_id = self.lead_id is not None
        has_ref = self.lead_ref is not None
        if has_id == has_ref:
            raise ValueError("Provide exactly one of lead_id or lead_ref")
        return self


class ContactUpdate(OrmBaseModel):
    # Частичный апдейт: можно сменить статус, оператора и/или payload
    status: Optional[ContactStatus] = None
    operator_id: Optional[int] = None
    payload: Optional[Dict[str, Any]] = None

    @field_validator("payload")
    @classmethod
    def _payload_non_empty_dict(cls, v: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        # Разрешаем пустой/None; если задан — должен быть словарём (это уже гарантирует типизация)
        return v


class ContactRead(OrmBaseModel):
    id: int
    lead_id: int
    source_id: int
    operator_id: Optional[int] = None
    status: ContactStatus
    payload: Optional[Dict[str, Any]] = None
    created_at: datetime
    closed_at: Optional[datetime] = None


__all__ = [
    "ContactCreate",
    "ContactUpdate",
    "ContactRead",
]
