"""Controller de recetas: coordina las Views (plantillas) con el Model Receta.

Contiene la lógica de flujo de F1-F6 y F8. No genera HTML ni ejecuta SQL
directamente; delega en `views.templates` y en los modelos de `models/`.
"""

from __future__ import annotations

import sqlite3

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse

from recetas_app.controllers.deps import get_db
from recetas_app.models.categoria import Categoria
from recetas_app.models.receta import Receta
from recetas_app.views import templates

router = APIRouter()


def _construir_ingredientes(nombres: list[str], cantidades: list[str], unidades: list[str]) -> list[dict]:
    ingredientes = []
    for nombre, cantidad, unidad in zip(nombres, cantidades, unidades):
        if not nombre or not nombre.strip():
            continue
        try:
            cantidad_num = float(cantidad) if cantidad not in (None, "") else 0.0
        except ValueError:
            cantidad_num = 0.0
        ingredientes.append({"nombre": nombre.strip(), "cantidad": cantidad_num, "unidad": (unidad or "").strip()})
    return ingredientes


def _construir_pasos(instrucciones: list[str]) -> list[str]:
    return [p.strip() for p in instrucciones if p and p.strip()]


@router.get("/")
def listar_recetas(
    request: Request,
    nombre: str | None = None,
    categoria_id: int | None = None,
    ingrediente: str | None = None,
    msg: str | None = None,
    tipo: str | None = None,
    conn: sqlite3.Connection = Depends(get_db),
):
    recetas = Receta.listar(conn, nombre=nombre, categoria_id=categoria_id, ingrediente=ingrediente)
    categorias = Categoria.listar(conn)
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "recetas": recetas,
            "categorias": categorias,
            "filtros": {"nombre": nombre, "categoria_id": categoria_id, "ingrediente": ingrediente},
            "mensaje": msg,
            "tipo_mensaje": tipo,
        },
    )


@router.get("/recetas/nuevo")
def form_nueva_receta(request: Request, conn: sqlite3.Connection = Depends(get_db)):
    categorias = Categoria.listar(conn)
    return templates.TemplateResponse(
        request, "formulario.html", {"receta": None, "categorias": categorias, "accion": "/recetas/nuevo"}
    )


@router.post("/recetas/nuevo")
def crear_receta(
    nombre: str = Form(...),
    categoria: str = Form(""),
    tiempo_preparacion_min: int = Form(0),
    porciones: int = Form(1),
    descripcion: str = Form(""),
    ingrediente_nombre: list[str] = Form([]),
    ingrediente_cantidad: list[str] = Form([]),
    ingrediente_unidad: list[str] = Form([]),
    paso_instruccion: list[str] = Form([]),
    conn: sqlite3.Connection = Depends(get_db),
):
    categoria_id = Categoria.obtener_o_crear(conn, categoria).id if categoria.strip() else None
    ingredientes = _construir_ingredientes(ingrediente_nombre, ingrediente_cantidad, ingrediente_unidad)
    pasos = _construir_pasos(paso_instruccion)

    receta = Receta.crear(
        conn, nombre, categoria_id, tiempo_preparacion_min, max(porciones, 1), descripcion, ingredientes, pasos
    )
    return RedirectResponse(f"/recetas/{receta.id}?msg=Receta creada correctamente", status_code=303)


@router.get("/recetas/{receta_id}")
def ver_receta(
    receta_id: int,
    request: Request,
    porciones: int | None = None,
    msg: str | None = None,
    tipo: str | None = None,
    conn: sqlite3.Connection = Depends(get_db),
):
    receta = Receta.obtener(conn, receta_id)
    if not receta:
        return RedirectResponse("/?msg=Receta no encontrada&tipo=error", status_code=303)

    porciones_actuales = porciones or receta.porciones
    ingredientes = receta.escalar_ingredientes(porciones_actuales)

    return templates.TemplateResponse(
        request,
        "detalle.html",
        {
            "receta": receta,
            "ingredientes": ingredientes,
            "porciones_actuales": porciones_actuales,
            "mensaje": msg,
            "tipo_mensaje": tipo,
        },
    )


@router.get("/recetas/{receta_id}/editar")
def form_editar_receta(receta_id: int, request: Request, conn: sqlite3.Connection = Depends(get_db)):
    receta = Receta.obtener(conn, receta_id)
    if not receta:
        return RedirectResponse("/?msg=Receta no encontrada&tipo=error", status_code=303)
    categorias = Categoria.listar(conn)
    return templates.TemplateResponse(
        request,
        "formulario.html",
        {"receta": receta, "categorias": categorias, "accion": f"/recetas/{receta_id}/editar"},
    )


@router.post("/recetas/{receta_id}/editar")
def editar_receta(
    receta_id: int,
    nombre: str = Form(...),
    categoria: str = Form(""),
    tiempo_preparacion_min: int = Form(0),
    porciones: int = Form(1),
    descripcion: str = Form(""),
    ingrediente_nombre: list[str] = Form([]),
    ingrediente_cantidad: list[str] = Form([]),
    ingrediente_unidad: list[str] = Form([]),
    paso_instruccion: list[str] = Form([]),
    conn: sqlite3.Connection = Depends(get_db),
):
    categoria_id = Categoria.obtener_o_crear(conn, categoria).id if categoria.strip() else None
    ingredientes = _construir_ingredientes(ingrediente_nombre, ingrediente_cantidad, ingrediente_unidad)
    pasos = _construir_pasos(paso_instruccion)

    receta = Receta.actualizar(
        conn, receta_id, nombre, categoria_id, tiempo_preparacion_min, max(porciones, 1), descripcion, ingredientes, pasos
    )
    if not receta:
        return RedirectResponse("/?msg=Receta no encontrada&tipo=error", status_code=303)
    return RedirectResponse(f"/recetas/{receta_id}?msg=Receta actualizada correctamente", status_code=303)


@router.post("/recetas/{receta_id}/eliminar")
def eliminar_receta(receta_id: int, conn: sqlite3.Connection = Depends(get_db)):
    Receta.eliminar(conn, receta_id)
    return RedirectResponse("/?msg=Receta eliminada&tipo=exito", status_code=303)
