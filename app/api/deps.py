# app/api/deps.py
from __future__ import annotations

from typing import Generator

from sqlalchemy.orm import Session

from app.db.session import get_db as _get_db


def get_db() -> Generator[Session, None, None]:
    """
    DI-зависимость FastAPI: выдаёт sync Session.
    Обёртка над app.db.session.get_db.
    """
    for db in _get_db():
        yield db


__all__ = ["get_db"]
