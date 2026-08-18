"""Modelo Receta: agregado principal (receta + ingredientes + pasos)."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass, field
from datetime import datetime, timezone

from recetas_app.models.ingrediente import Ingrediente
from recetas_app.models.paso import Paso


@dataclass
class Receta:
    id: int | None
    nombre: str
    categoria_id: int | None
    tiempo_preparacion_min: int
    porciones: int
    descripcion: str
    fecha_creacion: str
    categoria_nombre: str | None = None
    ingredientes: list[Ingrediente] = field(default_factory=list)
    pasos: list[Paso] = field(default_factory=list)

    # ---- Lectura ---------------------------------------------------------

    @staticmethod
    def listar(
        conn: sqlite3.Connection,
        nombre: str | None = None,
        categoria_id: int | None = None,
        ingrediente: str | None = None,
    ) -> list["Receta"]:
        """Lista recetas (sin ingredientes/pasos cargados) con filtros opcionales (F6)."""
        sql = (
            "SELECT r.id, r.nombre, r.categoria_id, r.tiempo_preparacion_min, "
            "r.porciones, r.descripcion, r.fecha_creacion, c.nombre AS categoria_nombre "
            "FROM recetas r LEFT JOIN categorias c ON c.id = r.categoria_id"
        )
        condiciones = []
        params: list = []

        if ingrediente:
            sql += " JOIN ingredientes i ON i.receta_id = r.id"
            condiciones.append("i.nombre LIKE ?")
            params.append(f"%{ingrediente.strip()}%")
        if nombre:
            condiciones.append("r.nombre LIKE ?")
            params.append(f"%{nombre.strip()}%")
        if categoria_id:
            condiciones.append("r.categoria_id = ?")
            params.append(categoria_id)

        if condiciones:
            sql += " WHERE " + " AND ".join(condiciones)
        sql += " GROUP BY r.id ORDER BY r.nombre"

        filas = conn.execute(sql, params).fetchall()
        return [Receta._desde_fila(f) for f in filas]

    @staticmethod
    def obtener(conn: sqlite3.Connection, receta_id: int) -> "Receta | None":
        fila = conn.execute(
            "SELECT r.id, r.nombre, r.categoria_id, r.tiempo_preparacion_min, "
            "r.porciones, r.descripcion, r.fecha_creacion, c.nombre AS categoria_nombre "
            "FROM recetas r LEFT JOIN categorias c ON c.id = r.categoria_id "
            "WHERE r.id = ?",
            (receta_id,),
        ).fetchone()
        if not fila:
            return None
        receta = Receta._desde_fila(fila)
        receta.ingredientes = Ingrediente.listar_por_receta(conn, receta_id)
        receta.pasos = Paso.listar_por_receta(conn, receta_id)
        return receta

    @staticmethod
    def _desde_fila(fila: sqlite3.Row) -> "Receta":
        return Receta(
            id=fila["id"],
            nombre=fila["nombre"],
            categoria_id=fila["categoria_id"],
            tiempo_preparacion_min=fila["tiempo_preparacion_min"],
            porciones=fila["porciones"],
            descripcion=fila["descripcion"] or "",
            fecha_creacion=fila["fecha_creacion"],
            categoria_nombre=fila["categoria_nombre"],
        )

    # ---- Escritura ---------------------------------------------------------

    @staticmethod
    def crear(
        conn: sqlite3.Connection,
        nombre: str,
        categoria_id: int | None,
        tiempo_preparacion_min: int,
        porciones: int,
        descripcion: str,
        ingredientes: list[dict],
        pasos: list[str],
    ) -> "Receta":
        fecha = datetime.now(timezone.utc).isoformat(timespec="seconds")
        cur = conn.execute(
            "INSERT INTO recetas (nombre, categoria_id, tiempo_preparacion_min, "
            "porciones, descripcion, fecha_creacion) VALUES (?, ?, ?, ?, ?, ?)",
            (nombre.strip(), categoria_id, tiempo_preparacion_min, porciones, descripcion.strip(), fecha),
        )
        receta_id = cur.lastrowid

        for orden, ing in enumerate(ingredientes):
            Ingrediente.crear(conn, receta_id, ing["nombre"], ing["cantidad"], ing["unidad"], orden)
        for numero, instruccion in enumerate(pasos, start=1):
            Paso.crear(conn, receta_id, numero, instruccion)

        conn.commit()
        return Receta.obtener(conn, receta_id)

    @staticmethod
    def actualizar(
        conn: sqlite3.Connection,
        receta_id: int,
        nombre: str,
        categoria_id: int | None,
        tiempo_preparacion_min: int,
        porciones: int,
        descripcion: str,
        ingredientes: list[dict],
        pasos: list[str],
    ) -> "Receta | None":
        conn.execute(
            "UPDATE recetas SET nombre = ?, categoria_id = ?, tiempo_preparacion_min = ?, "
            "porciones = ?, descripcion = ? WHERE id = ?",
            (nombre.strip(), categoria_id, tiempo_preparacion_min, porciones, descripcion.strip(), receta_id),
        )
        # Reemplaza ingredientes y pasos por la nueva lista (más simple y consistente)
        Ingrediente.eliminar_por_receta(conn, receta_id)
        Paso.eliminar_por_receta(conn, receta_id)
        for orden, ing in enumerate(ingredientes):
            Ingrediente.crear(conn, receta_id, ing["nombre"], ing["cantidad"], ing["unidad"], orden)
        for numero, instruccion in enumerate(pasos, start=1):
            Paso.crear(conn, receta_id, numero, instruccion)

        conn.commit()
        return Receta.obtener(conn, receta_id)

    @staticmethod
    def eliminar(conn: sqlite3.Connection, receta_id: int) -> None:
        conn.execute("DELETE FROM recetas WHERE id = ?", (receta_id,))
        conn.commit()

    # ---- Reglas de negocio ---------------------------------------------------

    def escalar_ingredientes(self, nuevas_porciones: int) -> list[Ingrediente]:
        """Devuelve los ingredientes con cantidades recalculadas para F8."""
        if not self.porciones or nuevas_porciones <= 0:
            return list(self.ingredientes)
        factor = nuevas_porciones / self.porciones
        return [ing.escalado(factor) for ing in self.ingredientes]
