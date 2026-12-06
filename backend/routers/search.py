"""
routers/search.py — Endpoint de busca via Overpass API.
"""

import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from requests.exceptions import RequestException, Timeout as RequestTimeout

from services import overpass, lead_service

router = APIRouter(prefix="/api/search", tags=["search"])


class SearchRequest(BaseModel):
    business_type: str = Field(min_length=1, max_length=80)
    city:          str = Field(min_length=1, max_length=200)
    neighborhood:  str = Field(default="", max_length=100)
    radius_km:     float = Field(default=5.0, gt=0, le=100)
    max_results:   int = Field(default=50, ge=1, le=500)


@router.get("/types")
def get_types():
    return {"types": overpass.get_business_types()}


@router.post("")
def search(req: SearchRequest):
    try:
        results = overpass.search_businesses(
            req.business_type, req.city,
            req.neighborhood, req.radius_km, req.max_results,
        )
        return lead_service.insert_many(results)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except (TimeoutError, RequestTimeout):
        raise HTTPException(status_code=504, detail="Timeout. Reduza o raio e tente novamente.")
    except RequestException as e:
        raise HTTPException(
            status_code=502,
            detail="Não foi possível consultar os serviços do OpenStreetMap.",
        ) from e
    except Exception as e:
        logging.exception("Falha ao processar busca de leads.")
        raise HTTPException(
            status_code=500,
            detail="Falha interna ao processar a busca.",
        ) from e
