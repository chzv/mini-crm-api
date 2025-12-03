# app/api/routers/operators.py
from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.operator import Operator
from app.repositories.operator_repo import OperatorRepository
from app.schemas.operator import OperatorCreate, OperatorRead, OperatorUpdate

router = APIRouter(prefix="/operators", tags=["operators"])


@router.post("", response_model=OperatorRead, status_code=status.HTTP_201_CREATED)
def create_operator(payload: OperatorCreate, db: Session = Depends(get_db)) -> Operator:
    op = Operator(name=payload.name, is_active=payload.is_active, load_limit=payload.load_limit)
    db.add(op)
    db.commit()
    db.refresh(op)
    return op


@router.get("", response_model=List[OperatorRead])
def list_operators(db: Session = Depends(get_db)) -> List[Operator]:
    return OperatorRepository.list_all(db)


@router.get("/{operator_id}", response_model=OperatorRead)
def get_operator(operator_id: int, db: Session = Depends(get_db)) -> Operator:
    op = OperatorRepository.get_by_id(db, operator_id)
    if not op:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Operator not found")
    return op


@router.patch("/{operator_id}", response_model=OperatorRead)
def update_operator(
    operator_id: int, payload: OperatorUpdate, db: Session = Depends(get_db)
) -> Operator:
    op = OperatorRepository.get_by_id(db, operator_id)
    if not op:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Operator not found")

    if payload.name is not None:
        op.name = payload.name
    if payload.is_active is not None:
        op.is_active = payload.is_active
    if payload.load_limit is not None:
        op.load_limit = payload.load_limit

    db.commit()
    db.refresh(op)
    return op
