# app/schemas/source.py
from __future__ import annotations

from typing import Optional, Annotated

from pydantic import Field, field_validator

from app.schemas.common import OrmBaseModel


Name = Annotated[str, Field(min_length=1, max_length=120)]


class SourceBase(OrmBaseModel):
    name: Name

    @field_validator("name")
    @classmethod
    def _name_not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must not be blank")
        return v


class SourceCreate(SourceBase):
    pass


class SourceUpdate(OrmBaseModel):
    name: Optional[Name] = None

    @field_validator("name")
    @classmethod
    def _name_not_blank(cls, v: Optional[str]) -> Optional[str]:
        if v is not None and not v.strip():
            raise ValueError("name must not be blank")
        return v


class SourceRead(OrmBaseModel):
    id: int
    name: Name


__all__ = [
    "SourceCreate",
    "SourceUpdate",
    "SourceRead",
]
