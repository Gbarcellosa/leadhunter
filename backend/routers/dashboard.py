"""
routers/dashboard.py — Estatísticas para o dashboard.
"""

from fastapi import APIRouter
from services import lead_service

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
def get_stats():
    return lead_service.get_stats()
