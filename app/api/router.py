# app/api/router.py
from __future__ import annotations

from fastapi import APIRouter

from app.api.routers import contacts, leads, operators, sources, stats

api_router = APIRouter()
api_router.include_router(operators.router)
api_router.include_router(sources.router)
api_router.include_router(contacts.router)
api_router.include_router(leads.router)
api_router.include_router(stats.router)
