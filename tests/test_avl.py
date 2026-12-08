import pytest
from securecore.estruturas.avl import ArvoreAVL, NoAVL


# Teste das quatro rotações
@pytest.mark.parametrize("chaves", [
    [30, 20, 10],
    [10, 20, 30],
    [30, 10, 20],
    [10, 30, 20]
])
def test_rotacoes(chaves):
    arvore = ArvoreAVL()

    for chave in chaves:
        arvore.inserir(chave)

    assert arvore.raiz.chave == 20
    assert arvore.em_ordem() == [10, 20, 30]
    assert arvore.validar_balanceamento()


# Teste de inserção e busca
def test_insercao_busca():
    arvore = ArvoreAVL()

    for chave in [30, 20, 40]:
        arvore.inserir(chave)

    assert arvore.buscar(20).chave == 20
    assert arvore.buscar(40).chave == 40
    assert arvore.buscar(99) is None


# Teste dos percursos
def test_percursos():
    arvore = ArvoreAVL()

    for chave in [30, 20, 40, 10, 25, 35, 50]:
        arvore.inserir(chave)

    assert arvore.em_ordem() == [10, 20, 25, 30, 35, 40, 50]
    assert arvore.pre_ordem() == [30, 20, 10, 25, 40, 35, 50]
    assert arvore.pos_ordem() == [10, 25, 20, 35, 50, 40, 30]


# Teste da altura
def test_altura():
    arvore = ArvoreAVL()

    assert arvore.altura() == 0

    arvore.inserir(30)
    assert arvore.altura() == 1

    for chave in [20, 40, 10, 25, 35, 50]:
        arvore.inserir(chave)

    assert arvore.altura() == 3


# Teste de chaves duplicadas
def test_chaves_duplicadas():
    arvore = ArvoreAVL()

    arvore.inserir(20)
    arvore.inserir(20)
    arvore.inserir(20)

    assert arvore.em_ordem() == [20]


# Teste do balanceamento
def test_balanceamento():
    arvore = ArvoreAVL()

    for chave in range(1, 101):
        arvore.inserir(chave)

    assert arvore.validar_balanceamento()


# Teste de árvore desbalanceada
def test_desbalanceamento():
    arvore = ArvoreAVL()

    arvore.raiz = NoAVL(30)
    arvore.raiz.esquerda = NoAVL(20)
    arvore.raiz.esquerda.esquerda = NoAVL(10)

    assert not arvore.validar_balanceamento()