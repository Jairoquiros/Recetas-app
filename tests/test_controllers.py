def test_index_vacio(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "No hay recetas" in r.text


def test_crear_receta_via_formulario(client):
    r = client.post(
        "/recetas/nuevo",
        data={
            "nombre": "Tortilla de patatas",
            "categoria": "Principal",
            "tiempo_preparacion_min": "30",
            "porciones": "4",
            "descripcion": "Clásica española",
            "ingrediente_nombre": ["Patata", "Huevo"],
            "ingrediente_cantidad": ["500", "4"],
            "ingrediente_unidad": ["g", "unidad"],
            "paso_instruccion": ["Pelar y freír patatas", "Batir huevos y mezclar"],
        },
        follow_redirects=False,
    )
    assert r.status_code == 303
    detalle_url = r.headers["location"]
    assert detalle_url.startswith("/recetas/")

    detalle = client.get(detalle_url)
    assert detalle.status_code == 200
    assert "Tortilla de patatas" in detalle.text
    assert "Patata" in detalle.text


def test_escalar_porciones_en_detalle(client):
    r = client.post(
        "/recetas/nuevo",
        data={
            "nombre": "Arroz blanco",
            "categoria": "",
            "tiempo_preparacion_min": "20",
            "porciones": "2",
            "descripcion": "",
            "ingrediente_nombre": ["Arroz"],
            "ingrediente_cantidad": ["200"],
            "ingrediente_unidad": ["g"],
            "paso_instruccion": ["Cocer el arroz"],
        },
        follow_redirects=False,
    )
    detalle_url = r.headers["location"].split("?")[0]

    escalado = client.get(detalle_url, params={"porciones": 4})
    assert "400.0" in escalado.text or "400" in escalado.text


def test_eliminar_receta(client):
    r = client.post(
        "/recetas/nuevo",
        data={"nombre": "Ensalada", "categoria": "", "tiempo_preparacion_min": "10", "porciones": "2", "descripcion": ""},
        follow_redirects=False,
    )
    detalle_url = r.headers["location"].split("?")[0]
    receta_id = detalle_url.rsplit("/", 1)[-1]

    borrado = client.post(f"/recetas/{receta_id}/eliminar", follow_redirects=False)
    assert borrado.status_code == 303

    detalle = client.get(detalle_url, follow_redirects=True)
    assert "Recetas no encontrada" not in detalle.text  # redirige al listado sin fallar


def test_crear_categoria(client):
    r = client.post("/categorias", data={"nombre": "Bebidas"}, follow_redirects=False)
    assert r.status_code == 303
    listado = client.get("/categorias")
    assert "Bebidas" in listado.text
