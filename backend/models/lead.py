"""
models/lead.py — Modelo de dados do Lead.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


@dataclass
class Lead:
    id:           Optional[int] = None
    osm_id:       str   = ""
    name:         str   = ""
    category:     str   = ""
    address:      str   = ""
    city:         str   = ""
    neighborhood: str   = ""
    latitude:     float = 0.0
    longitude:    float = 0.0
    phone:        str   = ""
    website:      str   = ""
    email:        str   = ""
    status:       str   = "Não Contatado"
    observations: str   = ""
    source:       str   = "OpenStreetMap"
    created_at:   str   = field(default_factory=_now)
    updated_at:   str   = field(default_factory=_now)

    def to_dict(self) -> dict:
        return {
            "id":           self.id,
            "osm_id":       self.osm_id,
            "name":         self.name,
            "category":     self.category,
            "address":      self.address,
            "city":         self.city,
            "neighborhood": self.neighborhood,
            "latitude":     self.latitude,
            "longitude":    self.longitude,
            "phone":        self.phone,
            "website":      self.website,
            "email":        self.email,
            "status":       self.status,
            "observations": self.observations,
            "source":       self.source,
            "created_at":   self.created_at,
            "updated_at":   self.updated_at,
        }
