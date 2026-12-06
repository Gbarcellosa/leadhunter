"""
services/overpass.py — Integração com Overpass API + Nominatim.
"""

import math
import time
from typing import Dict, List, Optional, Tuple

import requests

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL  = "https://overpass-api.de/api/interpreter"
HEADERS       = {"User-Agent": "LeadHunter/2.0 (contato@leadhunter.app)"}

OSM_TAG_MAP: Dict[str, List[Tuple[str, str]]] = {
    "Academia":             [("leisure", "fitness_centre"), ("sport", "gym")],
    "Barbearia":            [("shop", "barber"), ("shop", "hairdresser")],
    "Clínica Estética":     [("shop", "beauty"), ("amenity", "beauty")],
    "Clínica Odontológica": [("amenity", "dentist")],
    "Clínica Médica":       [("amenity", "clinic"), ("amenity", "doctors")],
    "Escritório Contábil":  [("office", "accountant"), ("office", "tax_advisor")],
    "Farmácia":             [("amenity", "pharmacy")],
    "Imobiliária":          [("office", "estate_agent")],
    "Oficina Mecânica":     [("shop", "car_repair"), ("shop", "tyres")],
    "Pet Shop":             [("shop", "pet"), ("amenity", "veterinary")],
    "Restaurante":          [("amenity", "restaurant"), ("amenity", "fast_food")],
    "Supermercado":         [("shop", "supermarket"), ("shop", "convenience")],
    "Hotel / Pousada":      [("tourism", "hotel"), ("tourism", "guest_house")],
    "Escola / Curso":       [("amenity", "school"), ("amenity", "language_school")],
    "Loja de Informática":  [("shop", "computer"), ("shop", "electronics")],
}


def get_business_types() -> List[str]:
    return sorted(OSM_TAG_MAP.keys())


def geocode(city: str, neighborhood: str = "", country: str = "Brazil") -> Optional[Tuple[float, float]]:
    queries = []
    if neighborhood:
        queries.append(f"{neighborhood}, {city}, {country}")
    queries.append(f"{city}, {country}")

    for q in queries:
        resp = requests.get(
            NOMINATIM_URL,
            params={"q": q, "format": "json", "limit": 1},
            headers=HEADERS,
            timeout=12,
        )
        resp.raise_for_status()
        data = resp.json()
        if data:
            return float(data[0]["lat"]), float(data[0]["lon"])
        time.sleep(1)

    return None


def search_businesses(
    business_type: str,
    city: str,
    neighborhood: str = "",
    radius_km: float = 5.0,
    max_results: int = 50,
) -> List[Dict]:
    if business_type not in OSM_TAG_MAP:
        raise ValueError("Tipo de negócio inválido.")
    if not city or not city.strip():
        raise ValueError("Informe uma cidade.")
    if not math.isfinite(radius_km) or not 0 < radius_km <= 100:
        raise ValueError("O raio deve ser maior que zero e menor ou igual a 100 km.")
    if not isinstance(max_results, int) or isinstance(max_results, bool) or not 1 <= max_results <= 500:
        raise ValueError("A quantidade máxima deve estar entre 1 e 500.")

    city = city.strip()
    neighborhood = neighborhood.strip()
    coords = geocode(city, neighborhood)
    if not coords:
        raise ValueError(f"Localização não encontrada: {city}")

    lat, lon = coords
    radius_m = int(radius_km * 1000)
    tags     = OSM_TAG_MAP[business_type]

    parts = []
    for key, value in tags:
        f = f'(around:{radius_m},{lat},{lon})'
        parts.append(f'  node["{key}"="{value}"]{f};')
        parts.append(f'  way["{key}"="{value}"]{f};')

    query = '[out:json][timeout:40];\n(\n' + "\n".join(parts) + f'\n);\nout center {max_results};\n'

    resp = requests.post(OVERPASS_URL, data={"data": query}, headers=HEADERS, timeout=45)
    resp.raise_for_status()
    elements = resp.json().get("elements", [])

    results  = []
    seen_ids = set()

    for el in elements:
        tags_el = el.get("tags", {})
        name    = tags_el.get("name", "").strip()
        element_id = (el.get("type"), el.get("id"))
        if not name or element_id in seen_ids:
            continue
        seen_ids.add(element_id)

        if el["type"] == "node":
            lat_r = el.get("lat", 0.0)
            lon_r = el.get("lon", 0.0)
        else:
            center = el.get("center", {})
            lat_r  = center.get("lat", 0.0)
            lon_r  = center.get("lon", 0.0)

        street = tags_el.get("addr:street", "")
        number = tags_el.get("addr:housenumber", "")
        neigh  = tags_el.get("addr:neighbourhood") or tags_el.get("addr:suburb") or ""
        city_r = tags_el.get("addr:city") or city

        addr_parts = [p for p in [street, number, neigh] if p]
        address    = ", ".join(addr_parts) if addr_parts else "Endereço não disponível"

        results.append({
            "name":         name,
            "category":     business_type,
            "address":      address,
            "city":         city_r,
            "neighborhood": neigh,
            "latitude":     lat_r,
            "longitude":    lon_r,
            "phone":        tags_el.get("phone") or tags_el.get("contact:phone") or "",
            "website":      tags_el.get("website") or tags_el.get("contact:website") or "",
            "email":        tags_el.get("email") or tags_el.get("contact:email") or "",
            "osm_id":       str(el.get("id", "")),
        })

    return results
