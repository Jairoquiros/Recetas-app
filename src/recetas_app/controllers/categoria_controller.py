"""Controller de categorías (F7)."""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from recetas_app.controllers.deps import get_db
from recetas_app.models.categoria import Categoria
from recetas_app.views import templates

router = APIRouter()


@router.get("/categorias")
def listar_categorias(
    request: Request, msg: str | None = None, tipo: str | None = None, conn: sqlite3.Connection = Depends(get_db)
):
    categorias = Categoria.listar(conn)
    return templates.TemplateResponse(
        request, "categorias.html", {"categorias": categorias, "mensaje": msg, "tipo_mensaje": tipo}
    )


@router.post("/categorias")
def crear_categoria(nombre: str = Form(...), conn: sqlite3.Connection = Depends(get_db)):
    if nombre.strip():
        Categoria.obtener_o_crear(conn, nombre)
        conn.commit()
    return RedirectResponse("/categorias?msg=Categoría creada", status_code=303)
