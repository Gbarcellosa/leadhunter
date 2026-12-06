"""
database/db.py — Conexão e inicialização do banco SQLite.
Suporta caminho customizado via variável de ambiente LEADHUNTER_DB.
"""

import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

# Permite sobrescrever o caminho do banco (usado no .exe)
_env_path = os.environ.get("LEADHUNTER_DB")
if _env_path:
    DB_PATH = Path(_env_path)
else:
    DB_PATH = Path(__file__).parent.parent / "leadhunter.db"

SCHEMA_PATH = Path(__file__).parent / "schema.sql"


@contextmanager
def get_connection() -> Iterator[sqlite3.Connection]:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode=WAL")
        with conn:
            yield conn
    finally:
        conn.close()


def initialize_db() -> None:
    schema = SCHEMA_PATH.read_text(encoding="utf-8")
    with get_connection() as conn:
        conn.executescript(schema)
