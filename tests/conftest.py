import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from recetas_app.models.database import SCHEMA  # noqa: E402


@pytest.fixture
def conn():
    """Conexión SQLite en memoria con el esquema cargado, aislada por test."""
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(SCHEMA)
    yield connection
    connection.close()


@pytest.fixture
def client(conn):
    """TestClient de FastAPI con la dependencia de base de datos sustituida por `conn`."""
    from fastapi.testclient import TestClient

    from recetas_app.controllers import app_controller
    from recetas_app.controllers.deps import get_db

    app = app_controller.FastAPI(title="Recetas App test")
    app.mount(
        "/static",
        app_controller.StaticFiles(directory=str(app_controller.STATIC_DIR)),
        name="static",
    )
    from recetas_app.controllers import categoria_controller, receta_controller

    app.include_router(receta_controller.router)
    app.include_router(categoria_controller.router)
    app.dependency_overrides[get_db] = lambda: conn

    return TestClient(app)
