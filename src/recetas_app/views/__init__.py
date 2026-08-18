"""Capa View: renderizado de plantillas HTML (Jinja2). Sin acceso a datos ni lógica de negocio."""

from pathlib import Path

from fastapi.templating import Jinja2Templates

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
