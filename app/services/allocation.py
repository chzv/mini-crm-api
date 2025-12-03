# app/services/allocation.py
from __future__ import annotations

import random
from typing import Optional

from sqlalchemy.orm import Session

from app.repositories.operator_repo import OperatorRepository


def assign_operator(db: Session, source_id: int) -> Optional[int]:
    """
    Возвращает id оператора, доступного для source_id, по схеме «рулетка по весам».
    Учитываются только операторы:
      - назначенные на источник,
      - is_active = True,
      - с текущей нагрузкой (open) < load_limit,
      - с весом > 0.
    Если кандидатов нет — вернёт None.
    """
    candidates = OperatorRepository.get_available_for_source(db, source_id)
    # Берём только тех, у кого вес положительный
    positive = [c for c in candidates if int(c["weight"]) > 0]

    if not positive:
        return None

    operators = [c["operator"] for c in positive]
    weights = [int(c["weight"]) for c in positive]

    # Взвешенный случайный выбор (roulette wheel)
    chosen = random.choices(operators, weights=weights, k=1)[0]
    return int(chosen.id)


__all__ = ["assign_operator"]
