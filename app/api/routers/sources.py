# app/api/routers/sources.py
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.source import Source
from app.models.source_operator_weight import SourceOperatorWeight
from app.repositories.source_repo import SourceRepository
from app.schemas.common import OrmBaseModel
from app.schemas.source import SourceCreate, SourceRead, SourceUpdate

router = APIRouter(prefix="/sources", tags=["sources"])


@router.post("", response_model=SourceRead, status_code=status.HTTP_201_CREATED)
def create_source(payload: SourceCreate, db: Session = Depends(get_db)) -> Source:
    src = SourceRepository.create(db, name=payload.name)
    db.commit()
    db.refresh(src)
    return src


@router.get("", response_model=List[SourceRead])
def list_sources(db: Session = Depends(get_db)) -> List[Source]:
    return SourceRepository.list_all(db)


@router.get("/{source_id}", response_model=SourceRead)
def get_source(source_id: int, db: Session = Depends(get_db)) -> Source:
    src = SourceRepository.get_by_id(db, source_id)
    if not src:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")
    return src


@router.patch("/{source_id}", response_model=SourceRead)
def update_source(source_id: int, payload: SourceUpdate, db: Session = Depends(get_db)) -> Source:
    src = SourceRepository.update(db, source_id, name=payload.name)
    if not src:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")
    db.commit()
    db.refresh(src)
    return src


@router.delete("/{source_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_source(source_id: int, db: Session = Depends(get_db)) -> None:
    try:
        ok = SourceRepository.delete(db, source_id)
        if not ok:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Source not found")
        db.commit()
    except IntegrityError:
        db.rollback()
        # Есть связанные объекты (например, контакты) — конфликт удаления.
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Source is in use")


class WeightItem(OrmBaseModel):
    operator_id: int
    weight: int = Field(ge=0)


class WeightsResponse(OrmBaseModel):
    items: List[WeightItem]


@router.put("/{source_id}/weights", response_model=WeightsResponse)
def set_weights(source_id: int, body: WeightsResponse, db: Session = Depends(get_db)) -> WeightsResponse:
    # Нормализуем вход к паре (operator_id, weight)
    pairs = [(item.operator_id, item.weight) for item in body.items]
    SourceRepository.set_weights(db, source_id, pairs)
    db.commit()
    # Возврат актуальной конфигурации
    rows = SourceRepository.list_weights(db, source_id)
    return WeightsResponse(items=[WeightItem(operator_id=r.operator_id, weight=r.weight) for r in rows])


@router.get("/{source_id}/weights", response_model=WeightsResponse)
def list_weights(source_id: int, db: Session = Depends(get_db)) -> WeightsResponse:
    rows = SourceRepository.list_weights(db, source_id)
    return WeightsResponse(items=[WeightItem(operator_id=r.operator_id, weight=r.weight) for r in rows])
