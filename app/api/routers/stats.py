# app/api/routers/stats.py
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.contact import Contact, ContactStatus
from app.models.operator import Operator
from app.models.source import Source

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("/operators")
def stats_by_operators(db: Session = Depends(get_db)) -> List[dict]:
    """
    Срез по операторам: open/closed/total.
    """
    open_cnt = func.sum(case((Contact.status == ContactStatus.open, 1), else_=0))
    closed_cnt = func.sum(case((Contact.status == ContactStatus.closed, 1), else_=0))
    total_cnt = func.count(Contact.id)

    stmt = (
        select(
            Operator.id,
            Operator.name,
            open_cnt.label("open"),
            closed_cnt.label("closed"),
            total_cnt.label("total"),
        )
        .join(Contact, Contact.operator_id == Operator.id, isouter=True)
        .group_by(Operator.id, Operator.name)
        .order_by(Operator.id.asc())
    )
    rows = db.execute(stmt).all()
    return [
        {"operator_id": r.id, "operator_name": r.name, "open": int(r.open or 0), "closed": int(r.closed or 0), "total": int(r.total or 0)}
        for r in rows
    ]


@router.get("/sources")
def stats_by_sources(db: Session = Depends(get_db)) -> List[dict]:
    """
    Срез по источникам: open/closed/total.
    """
    open_cnt = func.sum(case((Contact.status == ContactStatus.open, 1), else_=0))
    closed_cnt = func.sum(case((Contact.status == ContactStatus.closed, 1), else_=0))
    total_cnt = func.count(Contact.id)

    stmt = (
        select(
            Source.id,
            Source.name,
            open_cnt.label("open"),
            closed_cnt.label("closed"),
            total_cnt.label("total"),
        )
        .join(Contact, Contact.source_id == Source.id, isouter=True)
        .group_by(Source.id, Source.name)
        .order_by(Source.id.asc())
    )
    rows = db.execute(stmt).all()
    return [
        {"source_id": r.id, "source_name": r.name, "open": int(r.open or 0), "closed": int(r.closed or 0), "total": int(r.total or 0)}
        for r in rows
    ]
