"""
routers/leads.py — CRUD de leads.
"""

from typing import Literal, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from services import lead_service

router = APIRouter(prefix="/api/leads", tags=["leads"])


class UpdateLeadBody(BaseModel):
    status:       Optional[Literal["Não Contatado", "Contatado", "Em Negociação", "Cliente", "Perdido"]] = None
    observations: Optional[str] = None
    phone:        Optional[str] = None
    website:      Optional[str] = None
    email:        Optional[str] = None


@router.get("")
def list_leads(
    category: Optional[str] = None,
    city:     Optional[str] = None,
    status:   Optional[str] = None,
):
    filters = {}
    if category: filters["category"] = category
    if city:     filters["city"]     = city
    if status:   filters["status"]   = status

    leads = lead_service.get_leads(filters or None)
    return {"leads": [l.to_dict() for l in leads], "total": len(leads)}


@router.get("/categories")
def list_categories():
    return {"categories": lead_service.get_categories()}


@router.get("/cities")
def list_cities():
    return {"cities": lead_service.get_cities()}


@router.get("/{lead_id}")
def get_lead(lead_id: int):
    lead = lead_service.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado.")
    return lead.to_dict()


@router.patch("/{lead_id}")
def update_lead(lead_id: int, body: UpdateLeadBody):
    lead = lead_service.get_lead_by_id(lead_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead não encontrado.")
    if not lead_service.update_lead(lead_id, body.model_dump(exclude_none=True)):
        raise HTTPException(status_code=404, detail="Lead não encontrado.")
    return {"ok": True}


@router.delete("/{lead_id}")
def delete_lead(lead_id: int):
    if not lead_service.delete_lead(lead_id):
        raise HTTPException(status_code=404, detail="Lead não encontrado.")
    return {"ok": True}
