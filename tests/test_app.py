from securecore import criar_app


def test_pagina_inicial():
    app = criar_app()
    cliente = app.test_client()

    resposta = cliente.get("/")

    assert resposta.status_code == 200