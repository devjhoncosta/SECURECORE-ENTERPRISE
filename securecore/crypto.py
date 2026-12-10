import base64

from .estruturas.avl import ArvoreAVL


LIMITE_MENSAGEM = 100
MODULO_CHAVES = 10007
MODULO_UNICODE = 1114112

# Geração das chaves utilizando AVL #
def gerar_chaves(tamanho, seed):
    if type(tamanho) is not int or not 1 <= tamanho <= LIMITE_MENSAGEM:
        raise ValueError("A mensagem deve ter entre 1 e 100 caracteres.")

    if type(seed) is not int or not 1 <= seed <= 10006:
        raise ValueError("A seed deve estar entre 1 e 10006.")

    arvore = ArvoreAVL()

    for i in range(tamanho):
        chave = (i * 31 + seed) % MODULO_CHAVES
        arvore.inserir(chave)

    return arvore