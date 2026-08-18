"""Conexión y esquema de la base de datos SQLite.

Este módulo es el único punto de la capa Model que sabe cómo conectarse
a la base de datos física. El resto de modelos reciben una conexión ya
abierta y trabajan sobre ella.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[3] / "data"
DB_PATH = DATA_DIR / "recetas.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS categorias (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre  TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS recetas (
    id                      INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre                  TEXT NOT NULL,
    categoria_id            INTEGER,
    tiempo_preparacion_min  INTEGER NOT NULL DEFAULT 0,
    porciones               INTEGER NOT NULL DEFAULT 1,
    descripcion             TEXT,
    fecha_creacion          TEXT NOT NULL,
    FOREIGN KEY (categoria_id) REFERENCES categorias(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS ingredientes (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    receta_id   INTEGER NOT NULL,
    nombre      TEXT NOT NULL,
    cantidad    REAL NOT NULL DEFAULT 0,
    unidad      TEXT NOT NULL DEFAULT '',
    orden       INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (receta_id) REFERENCES recetas(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS pasos (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    receta_id   INTEGER NOT NULL,
    numero      INTEGER NOT NULL,
    instruccion TEXT NOT NULL,
    FOREIGN KEY (receta_id) REFERENCES recetas(id) ON DELETE CASCADE
);
"""


def get_connection(db_path: Path | str = DB_PATH) -> sqlite3.Connection:
    """Abre (o crea) la base de datos y devuelve una conexión lista para usar."""
    Path(db_path).parent.mkdir(parents=True, exist_ok=True)
    # check_same_thread=False: FastAPI ejecuta las rutas síncronas en un
    # threadpool, así que la conexión (una por request, ver controllers/deps.py)
    # puede usarse desde un hilo distinto al que la abrió.
    conn = sqlite3.connect(db_path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: Path | str = DB_PATH) -> None:
    """Crea las tablas si no existen."""
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()
