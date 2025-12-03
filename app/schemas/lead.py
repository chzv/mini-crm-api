# app/schemas/lead.py
from __future__ import annotations

from datetime import datetime
from typing import Optional, Annotated

from pydantic import EmailStr, Field, field_validator, model_validator

from app.schemas.common import OrmBaseModel


ExternalKey = Annotated[str, Field(min_length=1, max_length=128)]
Phone = Annotated[str, Field(min_length=3, max_length=32)]  # мягкая проверка длины


class LeadBase(OrmBaseModel):
    external_key: Optional[ExternalKey] = None
    email: Optional[EmailStr] = None
    phone: Optional[Phone] = None

    @model_validator(mode="after")
    def _at_least_one_identifier(self):
        if not (self.external_key or self.email or self.phone):
            raise ValueError("At least one of external_key, email or phone must be provided")
        return self


class LeadCreate(LeadBase):
    pass


class LeadUpdate(OrmBaseModel):
    external_key: Optional[ExternalKey] = None
    email: Optional[EmailStr] = None
    phone: Optional[Phone] = None

    @model_validator(mode="after")
    def _at_least_one_present(self):
        # Для PATCH достаточно любого одного поля, но не все пустые
        if self.external_key is None and self.email is None and self.phone is None:
            raise ValueError("Provide at least one field to update")
        return self


class LeadRead(OrmBaseModel):
    id: int
    external_key: Optional[str] = None
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    created_at: datetime


# Удобная ссылка на лида при создании обращения
class LeadRef(LeadBase):
    """Референс на существующего/нового лида. Повторяет LeadBase-валидацию."""
    pass


__all__ = [
    "LeadCreate",
    "LeadUpdate",
    "LeadRead",
    "LeadRef",
]
