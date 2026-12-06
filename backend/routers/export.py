"""
routers/export.py — Exportação Excel.
"""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter
from fastapi.responses import Response

from services import lead_service, exporter

router = APIRouter(prefix="/api/export", tags=["export"])


@router.get("")
def export_excel(
    category: Optional[str] = None,
    city:     Optional[str] = None,
    status:   Optional[str] = None,
):
    filters = {}
    if category: filters["category"] = category
    if city:     filters["city"]     = city
    if status:   filters["status"]   = status

    leads    = lead_service.get_leads(filters or None)
    content  = exporter.export_to_bytes(leads)
    filename = f"leads_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

    return Response(
        content=content,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
