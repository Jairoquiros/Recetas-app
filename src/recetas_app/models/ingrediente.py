"""Modelo Ingrediente: ingredientes que componen una receta."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass
class Ingrediente:
    id: int | None
    receta_id: int
    nombre: str
    cantidad: float
    unidad: str
    orden: int = 0

    def escalado(self, factor: float) -> "Ingrediente":
        """Devuelve una copia con la cantidad escalada por `factor` (para F8)."""
        return Ingrediente(
            id=self.id,
            receta_id=self.receta_id,
            nombre=self.nombre,
            cantidad=round(self.cantidad * factor, 3),
            unidad=self.unidad,
            orden=self.orden,
        )

    @staticmethod
    def listar_por_receta(conn: sqlite3.Connection, receta_id: int) -> list["Ingrediente"]:
        filas = conn.execute(
            "SELECT id, receta_id, nombre, cantidad, unidad, orden "
            "FROM ingredientes WHERE receta_id = ? ORDER BY orden, id",
            (receta_id,),
        ).fetchall()
        return [
            Ingrediente(
                id=f["id"],
                receta_id=f["receta_id"],
                nombre=f["nombre"],
                cantidad=f["cantidad"],
                unidad=f["unidad"],
                orden=f["orden"],
            )
            for f in filas
        ]

    @staticmethod
    def crear(
        conn: sqlite3.Connection,
        receta_id: int,
        nombre: str,
        cantidad: float,
        unidad: str,
        orden: int,
    ) -> "Ingrediente":
        cur = conn.execute(
            "INSERT INTO ingredientes (receta_id, nombre, cantidad, unidad, orden) "
            "VALUES (?, ?, ?, ?, ?)",
            (receta_id, nombre.strip(), cantidad, unidad.strip(), orden),
        )
        return Ingrediente(
            id=cur.lastrowid,
            receta_id=receta_id,
            nombre=nombre.strip(),
            cantidad=cantidad,
            unidad=unidad.strip(),
            orden=orden,
        )

    @staticmethod
    def eliminar_por_receta(conn: sqlite3.Connection, receta_id: int) -> None:
        conn.execute("DELETE FROM ingredientes WHERE receta_id = ?", (receta_id,))
