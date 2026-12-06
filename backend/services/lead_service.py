"""
services/lead_service.py — Lógica de negócio: CRUD de leads.
"""

import sqlite3
from datetime import datetime
from typing import Dict, List, Optional

from database.db import get_connection
from models.lead import Lead


def _row_to_lead(row: sqlite3.Row) -> Lead:
    return Lead(
        id=row["id"],
        osm_id=row["osm_id"] or "",
        name=row["name"],
        category=row["category"] or "",
        address=row["address"] or "",
        city=row["city"] or "",
        neighborhood=row["neighborhood"] or "",
        latitude=row["latitude"] or 0.0,
        longitude=row["longitude"] or 0.0,
        phone=row["phone"] or "",
        website=row["website"] or "",
        email=row["email"] or "",
        status=row["status"] or "Não Contatado",
        observations=row["observations"] or "",
        source=row["source"] or "OpenStreetMap",
        created_at=row["created_at"] or "",
        updated_at=row["updated_at"] or "",
    )


def insert_lead(lead: Lead) -> Optional[int]:
    with get_connection() as conn:
        if lead.osm_id:
            exists = conn.execute(
                "SELECT id FROM leads WHERE osm_id = ?", (lead.osm_id,)
            ).fetchone()
            if exists:
                return None

        exists = conn.execute(
            "SELECT id FROM leads WHERE name=? AND city=? AND category=?",
            (lead.name, lead.city, lead.category),
        ).fetchone()
        if exists:
            return None

        cur = conn.execute(
            """INSERT INTO leads
               (osm_id, name, category, address, city, neighborhood,
                latitude, longitude, phone, website, email,
                status, observations, source, created_at, updated_at)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (
                lead.osm_id, lead.name, lead.category, lead.address,
                lead.city, lead.neighborhood, lead.latitude, lead.longitude,
                lead.phone, lead.website, lead.email,
                lead.status, lead.observations, lead.source,
                lead.created_at, lead.updated_at,
            ),
        )
        return cur.lastrowid


def insert_many(raw_results: list) -> Dict:
    now   = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    saved = 0
    dupes = 0

    for r in raw_results:
        lead = Lead(
            name=r["name"], category=r["category"],
            address=r["address"], city=r["city"],
            neighborhood=r["neighborhood"],
            latitude=r["latitude"], longitude=r["longitude"],
            phone=r["phone"], website=r["website"], email=r["email"],
            osm_id=r["osm_id"], created_at=now, updated_at=now,
        )
        if insert_lead(lead):
            saved += 1
        else:
            dupes += 1

    return {"total_found": len(raw_results), "saved": saved, "duplicates": dupes}


def get_leads(filters: Optional[Dict] = None) -> List[Lead]:
    query  = "SELECT * FROM leads WHERE 1=1"
    params = []

    if filters:
        if filters.get("category"):
            query += " AND category = ?"
            params.append(filters["category"])
        if filters.get("city"):
            query += " AND city LIKE ?"
            params.append(f"%{filters['city']}%")
        if filters.get("status"):
            query += " AND status = ?"
            params.append(filters["status"])

    query += " ORDER BY created_at DESC"

    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()
        return [_row_to_lead(r) for r in rows]


def get_lead_by_id(lead_id: int) -> Optional[Lead]:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
        return _row_to_lead(row) if row else None


def get_categories() -> List[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT category FROM leads WHERE category != '' ORDER BY category"
        ).fetchall()
        return [r[0] for r in rows]


def get_cities() -> List[str]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT DISTINCT city FROM leads WHERE city != '' ORDER BY city"
        ).fetchall()
        return [r[0] for r in rows]


def update_lead(lead_id: int, data: Dict) -> bool:
    allowed_fields = ("status", "observations", "phone", "website", "email")
    updates = [(field, data[field]) for field in allowed_fields if field in data and data[field] is not None]
    if not updates:
        return True

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    assignments = ", ".join(f"{field}=?" for field, _ in updates)
    values = [value for _, value in updates]
    with get_connection() as conn:
        cursor = conn.execute(
            f"UPDATE leads SET {assignments}, updated_at=? WHERE id=?",
            (*values, now, lead_id),
        )
        updated = bool(cursor.rowcount)
    return updated


def delete_lead(lead_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute("DELETE FROM leads WHERE id = ?", (lead_id,))
        deleted = bool(cursor.rowcount)
    return deleted


def get_stats() -> Dict:
    with get_connection() as conn:
        total = conn.execute("SELECT COUNT(*) FROM leads").fetchone()[0]
        by_status = dict(
            conn.execute("SELECT status, COUNT(*) FROM leads GROUP BY status").fetchall()
        )
        by_category = dict(
            conn.execute(
                "SELECT category, COUNT(*) as c FROM leads GROUP BY category ORDER BY c DESC LIMIT 10"
            ).fetchall()
        )
        by_day = conn.execute(
            """SELECT substr(created_at,1,10) as day, COUNT(*) as c
               FROM leads WHERE created_at >= date('now','-30 days')
               GROUP BY day ORDER BY day"""
        ).fetchall()

    return {
        "total":       total,
        "by_status":   by_status,
        "by_category": by_category,
        "by_day":      [{"day": r[0], "count": r[1]} for r in by_day],
    }
