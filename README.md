# Recetas-app

Aplicación web de recetas de cocina, construida con **arquitectura MVC** (Modelo-Vista-Controlador),
**FastAPI** + **Jinja2** para la interfaz web y **SQLite** para la persistencia. Gestionada con **uv**.

## Funcionalidades

- Listar y ver el detalle de recetas
- Crear, editar y eliminar recetas
- Buscar/filtrar por nombre, categoría o ingrediente
- Gestionar categorías
- Escalar ingredientes según el número de porciones deseado

## Estructura del proyecto (MVC)

```
src/recetas_app/
├── models/        # Acceso a datos (SQLite) y reglas de negocio
├── views/         # Plantillas Jinja2 (HTML) y estáticos (CSS)
├── controllers/    # Rutas FastAPI: orquestan Views y Models
└── main.py        # Punto de entrada
```

## Requisitos

- Python ≥ 3.11
- [uv](https://docs.astral.sh/uv/) instalado

## Instalación y ejecución

```bash
# Instala las dependencias y crea el entorno virtual
uv sync

# Levanta el servidor de desarrollo
uv run recetas
```

La aplicación queda disponible en **http://localhost:8000**.

También puedes ejecutarla directamente con uvicorn (con recarga automática en desarrollo):

```bash
uv run uvicorn recetas_app.main:app --reload
```

## Tests

```bash
uv run pytest
```

## Base de datos

Se crea automáticamente en `data/recetas.db` al arrancar la aplicación (SQLite, sin configuración
adicional). El archivo `.db` está excluido de git.
