# app/db/base.py
from __future__ import annotations

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Базовый класс для всех ORM-моделей проекта.
    """
    pass


# Удобный алиас для alembic и init_db-сценариев
metadata = Base.metadata

# --- Импорт всех моделей, чтобы alembic autogenerate видел таблицы ---
# Эти импорты можно удалить/изменить под фактический состав моделей.
# Сделаны «мягко»: приложение запускается даже если моделей пока нет.
try:
    # flake8: noqa
    from app.models import operator as _operator  # noqa: F401
    from app.models import lead as _lead  # noqa: F401
    from app.models import source as _source  # noqa: F401
    from app.models import contact as _contact  # noqa: F401
    from app.models import source_operator_weight as _sow  # noqa: F401
except Exception:
    # На этапе бутстрапа моделей может ещё не быть — это нормально.
    pass


__all__ = ["Base", "metadata"]
