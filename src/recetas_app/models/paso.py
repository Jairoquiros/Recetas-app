"""Modelo Paso: pasos de preparación (numerados) de una receta."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass
class Paso:
    id: int | None
    receta_id: int
    numero: int
    instruccion: str

    @staticmethod
    def listar_por_receta(conn: sqlite3.Connection, receta_id: int) -> list["Paso"]:
        filas = conn.execute(
            "SELECT id, receta_id, numero, instruccion FROM pasos "
            "WHERE receta_id = ? ORDER BY numero, id",
            (receta_id,),
        ).fetchall()
        return [
            Paso(id=f["id"], receta_id=f["receta_id"], numero=f["numero"], instruccion=f["instruccion"])
            for f in filas
        ]

    @staticmethod
    def crear(conn: sqlite3.Connection, receta_id: int, numero: int, instruccion: str) -> "Paso":
        cur = conn.execute(
            "INSERT INTO pasos (receta_id, numero, instruccion) VALUES (?, ?, ?)",
            (receta_id, numero, instruccion.strip()),
        )
        return Paso(id=cur.lastrowid, receta_id=receta_id, numero=numero, instruccion=instruccion.strip())

    @staticmethod
    def eliminar_por_receta(conn: sqlite3.Connection, receta_id: int) -> None:
        conn.execute("DELETE FROM pasos WHERE receta_id = ?", (receta_id,))
