# app/repositories/operator_repo.py
from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from sqlalchemy import Select, func, select
from sqlalchemy.orm import Session

from app.models.contact import Contact, ContactStatus
from app.models.operator import Operator
from app.models.source_operator_weight import SourceOperatorWeight


class OperatorRepository:
    @staticmethod
    def get_by_id(db: Session, operator_id: int) -> Optional[Operator]:
        return db.get(Operator, operator_id)

    @staticmethod
    def list_all(db: Session) -> List[Operator]:
        stmt: Select[Tuple[Operator]] = select(Operator).order_by(Operator.id.asc())
        return list(db.execute(stmt).scalars().all())

    @staticmethod
    def list_by_source_with_weights(
        db: Session, source_id: int
    ) -> List[Tuple[Operator, int]]:
        """
        Операторы, подключённые к источнику, с их весами.
        """
        stmt = (
            select(Operator, SourceOperatorWeight.weight)
            .join(SourceOperatorWeight, SourceOperatorWeight.operator_id == Operator.id)
            .where(SourceOperatorWeight.source_id == source_id)
            .order_by(Operator.id.asc())
        )
        rows = db.execute(stmt).all()
        # rows: List[Row[(Operator, int)]]
        return [(r[0], int(r[1])) for r in rows]

    @staticmethod
    def count_open_contacts(db: Session, operator_id: int) -> int:
        stmt = select(func.count()).select_from(Contact).where(
            Contact.operator_id == operator_id, Contact.status == ContactStatus.open
        )
        return int(db.execute(stmt).scalar_one())

    @staticmethod
    def get_available_for_source(
        db: Session, source_id: int
    ) -> List[Dict[str, object]]:
        """
        Доступные для назначения операторы по источнику:
        - только is_active=true
        - open_count(operator) < load_limit
        Возвращает список словарей: operator, weight, open_count, capacity_left.
        """
        # Подсчёт открытых обращений по операторам
        open_cnt_subq = (
            select(Contact.operator_id, func.count(Contact.id).label("open_cnt"))
            .where(Contact.status == ContactStatus.open)
            .group_by(Contact.operator_id)
            .subquery()
        )

        stmt = (
            select(
                Operator,
                SourceOperatorWeight.weight.label("weight"),
                func.coalesce(open_cnt_subq.c.open_cnt, 0).label("open_cnt"),
            )
            .join(SourceOperatorWeight, SourceOperatorWeight.operator_id == Operator.id)
            .join(open_cnt_subq, open_cnt_subq.c.operator_id == Operator.id, isouter=True)
            .where(SourceOperatorWeight.source_id == source_id, Operator.is_active.is_(True))
            .order_by(Operator.id.asc())
        )

        result: List[Dict[str, object]] = []
        for op, weight, open_cnt in db.execute(stmt).all():
            open_cnt = int(open_cnt or 0)
            # Фильтр по доступной ёмкости
            if open_cnt < op.load_limit:
                result.append(
                    {
                        "operator": op,
                        "weight": int(weight),
                        "open_count": open_cnt,
                        "capacity_left": int(op.load_limit - open_cnt),
                    }
                )
        return result
