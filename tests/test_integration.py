from io import BytesIO

import pytest

from securecore import criar_app, routes
from securecore.services import SistemaSecureCore


@pytest.fixture
def cliente(monkeypatch):
    monkeypatch.setattr(routes, "sistema", SistemaSecureCore())

    app = criar_app()
    app.config["TESTING"] = True

    return app.test_client()


# Integração entre filial e criptografia #
def test_filial_criptografia(cliente):
    cliente.post("/api/filiais", json={
        "codigo": "RJ01",
        "nome": "Rio de Janeiro",
        "seed": 1234
    })

    cifragem = cliente.post("/api/processar", json={
        "texto": "SecureCore",
        "modo": "cifrar",
        "filial": "RJ01"
    })

    assert cifragem.status_code == 200

    decifragem = cliente.post("/api/processar", json={
        "texto": cifragem.json["resultado"],
        "modo": "decifrar",
        "filial": "RJ01"
    })

    assert decifragem.status_code == 200
    assert decifragem.json["resultado"] == "SecureCore"


# Integração entre fila e histórico #
def test_fila_historico(cliente):
    cliente.post("/api/fila", json={
        "texto": "AVL!",
        "modo": "cifrar",
        "filial": "MATRIZ",
        "prioridade": 1
    })

    resposta = cliente.post("/api/fila/processar")

    assert resposta.status_code == 200
    assert cliente.get("/api/fila").json == []

    historico = cliente.get("/api/historico").json

    assert len(historico) == 1
    assert historico[0]["resultado"] == "xLTCh8KccQ=="


# Integração entre exportação e importação #
@pytest.mark.parametrize("formato", ["txt", "bat"])
def test_exportar_importar(cliente, formato):
    cliente.post("/api/processar", json={
        "texto": "AVL!",
        "modo": "cifrar",
        "filial": "MATRIZ"
    })

    arquivo = cliente.get(
        f"/api/historico/1/exportar?formato={formato}"
    )

    assert arquivo.status_code == 200

    importacao = cliente.post("/api/importar", data={
        "arquivo": (
            BytesIO(arquivo.data),
            f"mensagem.{formato}"
        )
    })

    assert importacao.status_code == 200

    resposta = cliente.post("/api/processar", json={
        "texto": importacao.json["texto"],
        "modo": "decifrar",
        "filial": "MATRIZ"
    })

    assert resposta.status_code == 200
    assert resposta.json["resultado"] == "AVL!"


# Proteção de filiais com mensagens pendentes #
def test_proteger_filial(cliente):
    cliente.post("/api/filiais", json={
        "codigo": "RJ01",
        "nome": "Rio de Janeiro",
        "seed": 1234
    })

    cliente.post("/api/fila", json={
        "texto": "Mensagem",
        "modo": "cifrar",
        "filial": "RJ01",
        "prioridade": 2
    })

    resposta = cliente.delete("/api/filiais/RJ01")

    assert resposta.status_code == 400

    cliente.post("/api/fila/processar")

    resposta = cliente.delete("/api/filiais/RJ01")

    assert resposta.status_code == 200


# Validação das estruturas integradas #
def test_estruturas_integradas(cliente):
    for i in range(20):
        resposta = cliente.post("/api/processar", json={
            "texto": f"Mensagem {i}",
            "modo": "cifrar",
            "filial": "MATRIZ"
        })

        assert resposta.status_code == 200

    assert routes.sistema.historico.validar_propriedades()
    assert routes.sistema.fila.validar_propriedades()
    assert len(cliente.get("/api/historico").json) == 20