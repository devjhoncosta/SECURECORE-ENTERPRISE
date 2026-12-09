import pytest

from securecore.estruturas.rubro_negra import (
    ArvoreRubroNegra,
    VERMELHO,
    PRETO
)


@pytest.mark.parametrize("chaves", [
    [30, 20, 10],
    [10, 20, 30],
    [30, 10, 20],
    [10, 30, 20]
])
def test_rotacoes(chaves):
    arvore = ArvoreRubroNegra()

    for chave in chaves:
        arvore.inserir(chave, chave)

    assert arvore.raiz.chave == 20
    assert arvore.em_ordem() == [10, 20, 30]
    assert arvore.validar_propriedades()


def test_recoloracao():
    arvore = ArvoreRubroNegra()

    for chave in [30, 20, 40, 10]:
        arvore.inserir(chave)

    assert arvore.raiz.cor == PRETO
    assert arvore.raiz.esquerda.cor == PRETO
    assert arvore.raiz.direita.cor == PRETO
    assert arvore.raiz.esquerda.esquerda.cor == VERMELHO
    assert arvore.validar_propriedades()


def test_busca():
    arvore = ArvoreRubroNegra()
    arvore.inserir(1, "Mensagem 1")
    arvore.inserir(2, "Mensagem 2")

    assert arvore.buscar(2).dados == "Mensagem 2"
    assert arvore.buscar(99) is None


def test_atualizacao():
    arvore = ArvoreRubroNegra()
    arvore.inserir(1, "Mensagem antiga")
    arvore.inserir(1, "Mensagem atualizada")

    assert arvore.buscar(1).dados == "Mensagem atualizada"
    assert arvore.em_ordem() == ["Mensagem atualizada"]


def test_listagem():
    arvore = ArvoreRubroNegra()

    for chave in [30, 10, 20, 50, 40]:
        arvore.inserir(chave, chave)

    assert arvore.em_ordem() == [10, 20, 30, 40, 50]


def test_intervalo():
    arvore = ArvoreRubroNegra()

    for chave in range(1, 11):
        arvore.inserir(chave, chave)

    assert arvore.consultar_intervalo(3, 7) == [3, 4, 5, 6, 7]
    assert arvore.consultar_intervalo(5, 5) == [5]
    assert arvore.consultar_intervalo(20, 30) == []
    assert arvore.consultar_intervalo(7, 3) == []


def test_arvore_vazia():
    arvore = ArvoreRubroNegra()

    assert arvore.validar_propriedades()
    assert arvore.em_ordem() == []
    assert arvore.buscar(1) is None


def test_cor_invalida():
    arvore = ArvoreRubroNegra()
    arvore.inserir(20)
    arvore.inserir(10)

    arvore.raiz.esquerda.cor = "azul"

    assert not arvore.validar_propriedades()


def test_raiz_vermelha():
    arvore = ArvoreRubroNegra()
    arvore.inserir(20)
    arvore.raiz.cor = VERMELHO

    assert not arvore.validar_propriedades()


def test_nil_vermelho():
    arvore = ArvoreRubroNegra()
    arvore.inserir(20)
    arvore.nil.cor = VERMELHO

    assert not arvore.validar_propriedades()


def test_vermelhos_consecutivos():
    arvore = ArvoreRubroNegra()

    for chave in [30, 20, 40, 10]:
        arvore.inserir(chave)

    arvore.raiz.esquerda.cor = VERMELHO

    assert not arvore.validar_propriedades()


def test_altura_negra_invalida():
    arvore = ArvoreRubroNegra()
    arvore.inserir(20)
    arvore.inserir(10)

    arvore.raiz.esquerda.cor = PRETO

    assert not arvore.validar_propriedades()


def test_balanceamento():
    arvore = ArvoreRubroNegra()

    for chave in range(1, 1001):
        arvore.inserir(chave, chave)
        assert arvore.validar_propriedades()

    assert arvore.em_ordem() == list(range(1, 1001))