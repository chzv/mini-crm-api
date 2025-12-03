# app/schemas/common.py
from __future__ import annotations

from enum import Enum

from pydantic import BaseModel, ConfigDict


class OrmBaseModel(BaseModel):
    """
    Базовый класс для всех схем.
    - from_attributes: позволяет отдавать ORM-объекты в response_model
    - populate_by_name: удобная работа с alias при необходимости
    - str_strip_whitespace: обрезает пробелы по краям строк
    """
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
        str_strip_whitespace=True,
    )


class ContactStatus(str, Enum):
    open = "open"
    closed = "closed"
