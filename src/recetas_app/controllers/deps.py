"""Dependencias de FastAPI (p. ej. conexión a base de datos por request)."""

from __future__ import annotations

import sqlite3
from typing import Iterator

from recetas_app.models.database import get_connection


def get_db() -> Iterator[sqlite3.Connection]:
    conn = get_connection()
    try:
        yield conn
    finally:
        conn.close()
