"""Controller principal: ensambla la aplicación FastAPI (routers + estáticos)."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from recetas_app.controllers import categoria_controller, receta_controller
from recetas_app.models.database import init_db

STATIC_DIR = Path(__file__).resolve().parent.parent / "views" / "static"


def crear_app() -> FastAPI:
    init_db()

    app = FastAPI(title="Recetas App", description="Aplicación de recetas de cocina (MVC)")
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    app.include_router(receta_controller.router)
    app.include_router(categoria_controller.router)

    return app
