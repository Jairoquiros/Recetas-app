"""Punto de entrada de la aplicación. Ejecutable con `uv run recetas`."""

from __future__ import annotations

import os

import uvicorn

from recetas_app.controllers.app_controller import crear_app

app = crear_app()


def run() -> None:
    host = os.environ.get("RECETAS_HOST", "0.0.0.0")
    port = int(os.environ.get("RECETAS_PORT", "8000"))
    uvicorn.run("recetas_app.main:app", host=host, port=port, reload=False)


if __name__ == "__main__":
    run()
