import pytest

from securecore import criar_app
from securecore import routes
from securecore.services import SistemaSecureCore


@pytest.fixture
def cliente(monkeypatch):
    monkeypatch.setattr(routes, "sistema", SistemaSecureCore())

    app = criar_app()
    app.config["TESTING"] = True

    return app.test_client()


# Teste de cifragem #
def test_cifrar(cliente):
    resposta = cliente.post("/api/processar", json={
        "texto": "AVL!",
        "modo": "cifrar",
        "filial": "MATRIZ"
    })

    assert resposta.status_code == 200
    assert resposta.json["resultado"] == "xLTCh8KccQ=="


# Teste de decifragem #
def test_decifrar(cliente):
    resposta = cliente.post("/api/processar", json={
        "texto": "xLTCh8KccQ==",
        "modo": "decifrar",
        "filial": "MATRIZ"
    })

    assert resposta.status_code == 200
    assert resposta.json["resultado"] == "AVL!"


# Teste de simulação #
def test_simular(cliente):
    resposta = cliente.post("/api/simular", json={
        "texto": "AVL!",
        "modo": "cifrar",
        "filial": "MATRIZ"
    })

    assert resposta.status_code == 200
    assert resposta.json["total_etapas"] == 4
    assert cliente.get("/api/historico").json == []


# Teste de cadastro de filial #
def test_cadastrar_filial(cliente):
    resposta = cliente.post("/api/filiais", json={
        "codigo": "RJ01",
        "nome": "Rio de Janeiro",
        "seed": 1234
    })

    assert resposta.status_code == 200
    assert resposta.json["seed"] == 1234


# Teste de consulta da matriz #
def test_consultar_matriz(cliente):
    resposta = cliente.get("/api/filiais/MATRIZ")

    assert resposta.status_code == 200
    assert resposta.json["seed"] == 2026


# Teste de proteção da matriz #
def test_remover_matriz(cliente):
    resposta = cliente.delete("/api/filiais/MATRIZ")

    assert resposta.status_code == 400


# Teste do histórico #
def test_historico(cliente):
    cliente.post("/api/processar", json={
        "texto": "AVL!",
        "modo": "cifrar",
        "filial": "MATRIZ"
    })

    resposta = cliente.get("/api/historico/1")

    assert resposta.status_code == 200
    assert resposta.json["id"] == 1


# Teste da fila de prioridades #
def test_prioridade_fila(cliente):
    cliente.post("/api/fila", json={
        "texto": "Normal",
        "modo": "cifrar",
        "filial": "MATRIZ",
        "prioridade": 3
    })

    cliente.post("/api/fila", json={
        "texto": "Urgente",
        "modo": "cifrar",
        "filial": "MATRIZ",
        "prioridade": 1
    })

    resposta = cliente.post("/api/fila/processar")

    assert resposta.status_code == 200
    assert resposta.json["texto"] == "Urgente"


# Teste de filial inexistente #
def test_filial_inexistente(cliente):
    resposta = cliente.get("/api/filiais/TESTE")

    assert resposta.status_code == 404


# Teste de dados inválidos #
def test_dados_invalidos(cliente):
    resposta = cliente.post("/api/processar", json={})

    assert resposta.status_code == 400


# Teste de rota inexistente #
def test_rota_inexistente(cliente):
    resposta = cliente.get("/api/teste")

    assert resposta.status_code == 404
    assert "erro" in resposta.json


# Teste de método inválido #
def test_metodo_invalido(cliente):
    resposta = cliente.get("/api/processar")

    assert resposta.status_code == 405
    assert "erro" in resposta.json