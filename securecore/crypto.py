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

# Cifragem da mensagem #
def cifrar(texto, seed):
    arvore = gerar_chaves(len(texto), seed)

    chaves_pre = arvore.pre_ordem()
    chaves_pos = arvore.pos_ordem()

    caracteres_cifrados = []

    for i, caractere in enumerate(texto):
        deslocamento = (chaves_pre[i] + chaves_pos[i]) % 256

        codigo = (ord(caractere) + deslocamento) % MODULO_UNICODE

        caracteres_cifrados.append(chr(codigo))

    mensagem_cifrada = "".join(caracteres_cifrados)

    resultado = base64.b64encode(
        mensagem_cifrada.encode("utf-8")
    ).decode("ascii")

    return resultado

# Decifragem da mensagem #
def decifrar(texto, seed):
    try:
        mensagem_cifrada = base64.b64decode(
            texto, validate=True
        ).decode("utf-8")

    except (ValueError, UnicodeError):
        raise ValueError("Mensagem Base64 inválida.")

    arvore = gerar_chaves(len(mensagem_cifrada), seed)

    chaves_pre = arvore.pre_ordem()
    chaves_pos = arvore.pos_ordem()

    caracteres_decifrados = []

    for i, caractere in enumerate(mensagem_cifrada):
        deslocamento = (chaves_pre[i] + chaves_pos[i]) % 256

        codigo = (ord(caractere) - deslocamento) % MODULO_UNICODE

        caracteres_decifrados.append(chr(codigo))

    return "".join(caracteres_decifrados)