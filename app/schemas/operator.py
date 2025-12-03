# app/schemas/operator.py
from __future__ import annotations

from datetime import datetime
from typing import Optional, Annotated

from pydantic import Field, field_validator

from app.schemas.common import OrmBaseModel


Name = Annotated[str, Field(min_length=1, max_length=120)]
NonNegativeInt = Annotated[int, Field(ge=0)]


class OperatorBase(OrmBaseModel):
    name: Name
    is_active: bool = True
    load_limit: NonNegativeInt = 10

    @field_validator("name")
    @classmethod
    def _name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must not be blank")
        return v


class OperatorCreate(OperatorBase):
    pass


class OperatorUpdate(OrmBaseModel):
    name: Optional[Name] = None
    is_active: Optional[bool] = None
    load_limit: Optional[NonNegativeInt] = None

    @field_validator("name")
    @classmethod
    def _name_not_blank(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("name must not be blank")
        return v


class OperatorRead(OrmBaseModel):
    id: int
    name: Name
    is_active: bool
    load_limit: NonNegativeInt
    created_at: datetime


__all__ = [
    "OperatorCreate",
    "OperatorUpdate",
    "OperatorRead",
]
