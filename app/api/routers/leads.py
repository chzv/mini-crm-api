# app/api/routers/leads.py
from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.models.lead import Lead
from app.repositories.contact_repo import ContactRepository
from app.schemas.contact import ContactRead
from app.schemas.lead import LeadRead

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("", response_model=List[LeadRead])
def list_leads(db: Session = Depends(get_db)) -> List[Lead]:
    return (
        db.query(Lead)
        .order_by(Lead.created_at.desc())
        .limit(200)
        .all()
    )


@router.get("/{lead_id}", response_model=LeadRead)
def get_lead(lead_id: int, db: Session = Depends(get_db)) -> Lead:
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return lead


@router.get("/{lead_id}/contacts", response_model=List[ContactRead])
def get_lead_contacts(lead_id: int, db: Session = Depends(get_db)):
    lead = db.get(Lead, lead_id)
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")
    return ContactRepository.list_by_lead(db, lead_id)
