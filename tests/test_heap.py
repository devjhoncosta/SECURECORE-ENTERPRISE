import pytest
from securecore.estruturas.heap import HeapMinimo


def test_insercao():
    heap = HeapMinimo()

    heap.inserir("A", 3)
    heap.inserir("B", 1)
    heap.inserir("C", 2)

    assert heap.peek()["dados"] == "B"
    assert heap.validar_propriedades()


def test_peek():
    heap = HeapMinimo()
    heap.inserir("Mensagem", 1)

    assert heap.peek()["dados"] == "Mensagem"
    assert len(heap.elementos) == 1


def test_remocao():
    heap = HeapMinimo()

    heap.inserir("A", 3)
    heap.inserir("B", 1)
    heap.inserir("C", 2)

    assert heap.remover()["dados"] == "B"
    assert heap.remover()["dados"] == "C"
    assert heap.remover()["dados"] == "A"
    assert heap.remover() is None


def test_fifo():
    heap = HeapMinimo()

    heap.inserir("Primeira", 2)
    heap.inserir("Segunda", 2)
    heap.inserir("Terceira", 2)

    assert heap.remover()["dados"] == "Primeira"
    assert heap.remover()["dados"] == "Segunda"
    assert heap.remover()["dados"] == "Terceira"


def test_heapify():
    heap = HeapMinimo()

    heap.heapify([
        ("A", 5),
        ("B", 3),
        ("C", 4),
        ("D", 1),
        ("E", 2)
    ])

    assert heap.peek()["dados"] == "D"
    assert heap.validar_propriedades()
    assert len(heap.elementos) == 5


def test_heapify_fifo():
    heap = HeapMinimo()

    heap.heapify([
        ("A", 2),
        ("B", 1),
        ("C", 1)
    ])

    heap.inserir("D", 1)

    assert heap.remover()["dados"] == "B"
    assert heap.remover()["dados"] == "C"
    assert heap.remover()["dados"] == "D"
    assert heap.remover()["dados"] == "A"


@pytest.mark.parametrize("prioridade", [0, 6, -1, 1.5, "1", True])
def test_prioridade_invalida(prioridade):
    heap = HeapMinimo()

    with pytest.raises(ValueError):
        heap.inserir("Mensagem", prioridade)


def test_heapify_invalido():
    heap = HeapMinimo()
    heap.inserir("Original", 1)

    with pytest.raises(ValueError):
        heap.heapify([("A", 2), ("B", 6)])

    assert heap.peek()["dados"] == "Original"
    assert len(heap.elementos) == 1


def test_heap_vazio():
    heap = HeapMinimo()

    assert heap.peek() is None
    assert heap.remover() is None
    assert heap.validar_propriedades()


def test_heapify_vazio():
    heap = HeapMinimo()
    heap.inserir("Mensagem", 1)
    heap.heapify([])

    assert heap.elementos == []
    assert heap.contador == 0


def test_heap_desorganizado():
    heap = HeapMinimo()

    heap.inserir("A", 1)
    heap.inserir("B", 5)
    heap.elementos.reverse()

    assert not heap.validar_propriedades()


def test_fifo_invalido():
    heap = HeapMinimo()

    heap.inserir("A", 2)
    heap.inserir("B", 2)
    heap.elementos.reverse()

    assert not heap.validar_propriedades()


def test_grande_quantidade():
    heap = HeapMinimo()

    for indice in range(1000):
        prioridade = indice % 5 + 1
        heap.inserir(indice, prioridade)

        assert heap.validar_propriedades()

    anterior = (0, -1)

    while heap.elementos:
        elemento = heap.remover()

        atual = (
            elemento["prioridade"],
            elemento["ordem"]
        )

        assert atual >= anterior
        assert heap.validar_propriedades()

        anterior = atual