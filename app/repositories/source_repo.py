# app/repositories/source_repo.py
from __future__ import annotations

from typing import Iterable, List, Optional, Sequence, Tuple

from sqlalchemy import Select, delete, select
from sqlalchemy.orm import Session

from app.models.source import Source
from app.models.source_operator_weight import SourceOperatorWeight


class SourceRepository:
    # -------- Source CRUD --------
    @staticmethod
    def create(db: Session, *, name: str) -> Source:
        src = Source(name=name)
        db.add(src)
        db.flush()  # чтобы получить id
        return src

    @staticmethod
    def get_by_id(db: Session, source_id: int) -> Optional[Source]:
        return db.get(Source, source_id)

    @staticmethod
    def get_by_name(db: Session, name: str) -> Optional[Source]:
        stmt: Select[Source] = select(Source).where(Source.name == name)
        return db.execute(stmt).scalars().first()

    @staticmethod
    def list_all(db: Session) -> List[Source]:
        stmt: Select[Source] = select(Source).order_by(Source.id.asc())
        return list(db.execute(stmt).scalars().all())

    @staticmethod
    def update(db: Session, source_id: int, *, name: Optional[str] = None) -> Optional[Source]:
        src = db.get(Source, source_id)
        if not src:
            return None
        if name is not None:
            src.name = name
        db.flush()
        return src

    @staticmethod
    def delete(db: Session, source_id: int) -> bool:
        """
        Возвращает True если удалено. Удаление может не пройти из-за внешних ключей (есть контакты).
        """
        src = db.get(Source, source_id)
        if not src:
            return False
        db.delete(src)
        db.flush()
        return True

    # -------- Weights management --------
    @staticmethod
    def set_weights(
        db: Session,
        source_id: int,
        weights: Sequence[Tuple[int, int]],
    ) -> List[SourceOperatorWeight]:
        """
        Полная замена конфигурации весов для source_id.
        weights: список (operator_id, weight>=0).
        """
        # Очистим прошлую конфигурацию
        db.execute(
            delete(SourceOperatorWeight).where(SourceOperatorWeight.source_id == source_id)
        )

        last = {}
        for operator_id, weight in weights:
            if weight < 0:
                raise ValueError("weight must be >= 0")
            last[operator_id] = weight  # последнее значение побеждает

        objs = [
            SourceOperatorWeight(source_id=source_id, operator_id=op_id, weight=w)
            for op_id, w in last.items()
        ]
        db.add_all(objs)
        db.flush()
        return objs

    @staticmethod
    def list_weights(db: Session, source_id: int) -> List[SourceOperatorWeight]:
        stmt = (
            select(SourceOperatorWeight)
            .where(SourceOperatorWeight.source_id == source_id)
            .order_by(SourceOperatorWeight.operator_id.asc())
        )
        return list(db.execute(stmt).scalars().all())
