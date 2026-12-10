import pytest

from securecore.estruturas.hash_aberto import (
    TabelaHash, VAZIO, OCUPADO, REMOVIDO
)


def test_cadastro_matriz():
    tabela = TabelaHash()

    assert tabela.buscar("MATRIZ")["seed"] == 2026
    assert tabela.quantidade == 1


def test_funcao_hash():
    tabela = TabelaHash()

    assert tabela._hash("RJ01") == tabela._hash("RJ01")
    assert 0 <= tabela._hash("RJ01") < tabela.capacidade


def test_insercao():
    tabela = TabelaHash()
    tabela.inserir("RJ01", "Rio de Janeiro", 100)

    assert tabela.buscar("RJ01")["nome"] == "Rio de Janeiro"
    assert tabela.quantidade == 2


def test_atualizacao():
    tabela = TabelaHash()
    tabela.inserir("RJ01", "Rio", 100)
    tabela.inserir("RJ01", "Rio de Janeiro", 200)

    assert tabela.buscar("RJ01")["seed"] == 200
    assert tabela.quantidade == 2


def test_busca_inexistente():
    tabela = TabelaHash()

    assert tabela.buscar("SP01") is None


def test_colisao():
    tabela = TabelaHash()
    tabela.inserir("A", "Filial A", 100)
    tabela.inserir("L", "Filial L", 200)

    assert tabela._hash("A") == tabela._hash("L")
    assert tabela.buscar("A")["seed"] == 100
    assert tabela.buscar("L")["seed"] == 200


def test_remocao():
    tabela = TabelaHash()
    tabela.inserir("RJ01", "Rio", 100)

    indice, _ = tabela._localizar("RJ01")

    assert tabela.remover("RJ01") is True
    assert tabela.buscar("RJ01") is None
    assert tabela.estados[indice] == REMOVIDO
    assert tabela.quantidade == 1


def test_remocao_inexistente():
    tabela = TabelaHash()

    assert tabela.remover("RJ01") is False


def test_busca_apos_remocao():
    tabela = TabelaHash()
    tabela.inserir("A", "Filial A", 100)
    tabela.inserir("L", "Filial L", 200)

    tabela.remover("A")

    assert tabela.buscar("L")["seed"] == 200


def test_reutilizacao_tombstone():
    tabela = TabelaHash()
    tabela.inserir("A", "Filial A", 100)
    tabela.inserir("L", "Filial L", 200)

    indice, _ = tabela._localizar("A")

    tabela.remover("A")
    tabela.inserir("W", "Filial W", 300)

    assert tabela.estados[indice] == OCUPADO
    assert tabela.tabela[indice]["codigo"] == "W"


def test_protecao_matriz():
    tabela = TabelaHash()

    with pytest.raises(ValueError):
        tabela.remover("MATRIZ")


def test_protecao_seed_matriz():
    tabela = TabelaHash()

    with pytest.raises(ValueError):
        tabela.inserir("MATRIZ", "Matriz", 100)


@pytest.mark.parametrize("seed", [0, -1, 10007, 1.5, "100", True])
def test_seed_invalida(seed):
    tabela = TabelaHash()

    with pytest.raises(ValueError):
        tabela.inserir("RJ01", "Rio", seed)


def test_fator_carga():
    tabela = TabelaHash()

    assert tabela.fator_carga() == pytest.approx(1 / 11)


def test_redimensionamento():
    tabela = TabelaHash()

    for i in range(7):
        tabela.inserir(str(i), f"Filial {i}", 100)

    assert tabela.capacidade == 23
    assert tabela.quantidade == 8
    assert tabela.fator_carga() <= 0.7
    assert tabela.buscar("MATRIZ")["seed"] == 2026

    for i in range(7):
        assert tabela.buscar(str(i)) is not None


def test_listagem():
    tabela = TabelaHash()
    tabela.inserir("RJ01", "Rio", 100)
    tabela.inserir("SP01", "São Paulo", 200)

    tabela.remover("RJ01")

    filiais = tabela.listar()
    codigos = [filial["codigo"] for filial in filiais]

    assert len(filiais) == 2
    assert "MATRIZ" in codigos
    assert "SP01" in codigos
    assert "RJ01" not in codigos


def test_protecao_dos_dados():
    tabela = TabelaHash()

    filial = tabela.buscar("MATRIZ")
    filial["seed"] = 100

    assert tabela.buscar("MATRIZ")["seed"] == 2026

    filiais = tabela.listar()
    filiais[0]["seed"] = 200

    assert tabela.buscar("MATRIZ")["seed"] == 2026


@pytest.mark.parametrize("capacidade", [0, -1, 1.5, True])
def test_capacidade_invalida(capacidade):
    with pytest.raises(ValueError):
        TabelaHash(capacidade)


def test_estados_iniciais():
    tabela = TabelaHash()

    assert tabela.estados.count(OCUPADO) == 1
    assert tabela.estados.count(VAZIO) == 10


def test_insercao_em_grande_escala():
    tabela = TabelaHash()

    for i in range(1000):
        tabela.inserir(str(i), f"Filial {i}", 100)

    assert tabela.quantidade == 1001
    assert tabela.fator_carga() <= 0.7

    for i in range(1000):
        assert tabela.buscar(str(i))["seed"] == 100