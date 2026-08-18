from recetas_app.models.categoria import Categoria
from recetas_app.models.receta import Receta


def test_crear_y_obtener_categoria(conn):
    cat = Categoria.crear(conn, "Postres")
    assert cat.id is not None
    assert Categoria.obtener(conn, cat.id).nombre == "Postres"


def test_obtener_o_crear_categoria_no_duplica(conn):
    a = Categoria.obtener_o_crear(conn, "Sopas")
    b = Categoria.obtener_o_crear(conn, "Sopas")
    assert a.id == b.id
    assert len(Categoria.listar(conn)) == 1


def test_crear_receta_con_ingredientes_y_pasos(conn):
    cat = Categoria.crear(conn, "Principal")
    receta = Receta.crear(
        conn,
        nombre="Lentejas guisadas",
        categoria_id=cat.id,
        tiempo_preparacion_min=45,
        porciones=4,
        descripcion="Receta clásica",
        ingredientes=[
            {"nombre": "Lentejas", "cantidad": 400, "unidad": "g"},
            {"nombre": "Zanahoria", "cantidad": 2, "unidad": "unidad"},
        ],
        pasos=["Sofreír la verdura", "Añadir lentejas y agua", "Cocer 30 minutos"],
    )
    assert receta.id is not None
    obtenida = Receta.obtener(conn, receta.id)
    assert obtenida.nombre == "Lentejas guisadas"
    assert len(obtenida.ingredientes) == 2
    assert len(obtenida.pasos) == 3
    assert obtenida.pasos[0].numero == 1


def test_listar_con_filtros(conn):
    cat = Categoria.crear(conn, "Postres")
    Receta.crear(conn, "Tarta de manzana", cat.id, 60, 8, "", [{"nombre": "Manzana", "cantidad": 3, "unidad": "unidad"}], [])
    Receta.crear(conn, "Sopa de verduras", None, 30, 4, "", [{"nombre": "Zanahoria", "cantidad": 2, "unidad": "unidad"}], [])

    assert len(Receta.listar(conn, nombre="tarta")) == 1
    assert len(Receta.listar(conn, categoria_id=cat.id)) == 1
    assert len(Receta.listar(conn, ingrediente="zanahoria")) == 1
    assert len(Receta.listar(conn)) == 2


def test_escalar_ingredientes():
    from recetas_app.models.ingrediente import Ingrediente
    from recetas_app.models.receta import Receta as RecetaModel

    receta = RecetaModel(
        id=1,
        nombre="Arroz",
        categoria_id=None,
        tiempo_preparacion_min=20,
        porciones=2,
        descripcion="",
        fecha_creacion="",
        ingredientes=[Ingrediente(id=1, receta_id=1, nombre="Arroz", cantidad=200, unidad="g", orden=0)],
    )
    escalados = receta.escalar_ingredientes(4)
    assert escalados[0].cantidad == 400


def test_eliminar_receta_borra_ingredientes_en_cascada(conn):
    receta = Receta.crear(
        conn, "Tostadas", None, 5, 1, "", [{"nombre": "Pan", "cantidad": 2, "unidad": "unidad"}], ["Tostar el pan"]
    )
    Receta.eliminar(conn, receta.id)
    assert Receta.obtener(conn, receta.id) is None
    filas = conn.execute("SELECT COUNT(*) AS n FROM ingredientes WHERE receta_id = ?", (receta.id,)).fetchone()
    assert filas["n"] == 0
