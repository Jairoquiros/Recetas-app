"""Modelo Categoria: representa y persiste las categorías de recetas."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass
class Categoria:
    id: int | None
    nombre: str

    @staticmethod
    def listar(conn: sqlite3.Connection) -> list["Categoria"]:
        filas = conn.execute("SELECT id, nombre FROM categorias ORDER BY nombre").fetchall()
        return [Categoria(id=f["id"], nombre=f["nombre"]) for f in filas]

    @staticmethod
    def obtener(conn: sqlite3.Connection, categoria_id: int) -> "Categoria | None":
        fila = conn.execute(
            "SELECT id, nombre FROM categorias WHERE id = ?", (categoria_id,)
        ).fetchone()
        return Categoria(id=fila["id"], nombre=fila["nombre"]) if fila else None

    @staticmethod
    def obtener_por_nombre(conn: sqlite3.Connection, nombre: str) -> "Categoria | None":
        fila = conn.execute(
            "SELECT id, nombre FROM categorias WHERE nombre = ?", (nombre.strip(),)
        ).fetchone()
        return Categoria(id=fila["id"], nombre=fila["nombre"]) if fila else None

    @staticmethod
    def crear(conn: sqlite3.Connection, nombre: str) -> "Categoria":
        nombre = nombre.strip()
        cur = conn.execute("INSERT INTO categorias (nombre) VALUES (?)", (nombre,))
        conn.commit()
        return Categoria(id=cur.lastrowid, nombre=nombre)

    @staticmethod
    def obtener_o_crear(conn: sqlite3.Connection, nombre: str) -> "Categoria":
        """Devuelve la categoría existente con ese nombre o la crea si no existe."""
        nombre = nombre.strip()
        existente = Categoria.obtener_por_nombre(conn, nombre)
        return existente if existente else Categoria.crear(conn, nombre)
