import base64

from .estruturas.avl import ArvoreAVL


LIMITE_MENSAGEM = 100
MODULO_CHAVES = 10007
MODULO_UNICODE = 1114112

# Validação do texto recebido #
def validar_texto(texto):
    if not isinstance(texto, str):
        raise ValueError("A mensagem deve ser um texto.")

    if not texto:
        raise ValueError("A mensagem não pode estar vazia.")

    try:
        texto.encode("utf-8")
    except UnicodeError:
        raise ValueError("A mensagem contém caracteres Unicode inválidos.")
    
# Conversão segura de códigos Unicode #
def converter_caractere(codigo):
    if 0xD800 <= codigo <= 0xDFFF:
        raise ValueError("O processamento gerou um caractere Unicode inválido.")

    return chr(codigo)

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
    validar_texto(texto)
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
    validar_texto(texto)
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

        caracteres_decifrados.append(converter_caractere(codigo))

    return "".join(caracteres_decifrados)

# Converte os nós da AVL em dados para a interface #
def serializar_arvore(no):
    if no is None:
        return None

    return {
        "chave": no.chave,
        "altura": no.altura,
        "esquerda": serializar_arvore(no.esquerda),
        "direita": serializar_arvore(no.direita)
    }

# Registra cada etapa da construção da AVL #
def gerar_etapas_arvore(tamanho, seed):
    if type(tamanho) is not int or not 1 <= tamanho <= LIMITE_MENSAGEM:
        raise ValueError("A mensagem deve ter entre 1 e 100 caracteres.")

    if type(seed) is not int or not 1 <= seed <= 10006:
        raise ValueError("A seed deve estar entre 1 e 10006.")

    arvore = ArvoreAVL()
    etapas = []

    for i in range(tamanho):
        chave = (i * 31 + seed) % MODULO_CHAVES

        arvore.inserir(chave)

        etapas.append({
            "passo": i + 1,
            "chave": chave,
            "arvore": serializar_arvore(arvore.raiz),
            "rotacoes": arvore.rotacoes.copy(),
            "altura": arvore.altura(),
            "em_ordem": arvore.em_ordem(),
            "pre_ordem": arvore.pre_ordem(),
            "pos_ordem": arvore.pos_ordem()
        })

    return etapas

# Simulação da cifragem e decifragem #
def simular(texto, seed, modo):
    validar_texto(texto)
    if modo not in ("cifrar", "decifrar"):
        raise ValueError("Modo de processamento inválido.")

    if modo == "decifrar":
        try:
            mensagem = base64.b64decode(
                texto, validate=True
            ).decode("utf-8")

        except (ValueError, UnicodeError):
            raise ValueError("Mensagem Base64 inválida.")
    else:
        mensagem = texto

    etapas_arvore = gerar_etapas_arvore(len(mensagem), seed)

    chaves_pre = etapas_arvore[-1]["pre_ordem"]
    chaves_pos = etapas_arvore[-1]["pos_ordem"]

    etapas = []

    for i, caractere in enumerate(mensagem):
        deslocamento = (chaves_pre[i] + chaves_pos[i]) % 256

        codigo_original = ord(caractere)

        if modo == "cifrar":
            codigo_resultante = (
                codigo_original + deslocamento
            ) % MODULO_UNICODE
        else:
            codigo_resultante = (
                codigo_original - deslocamento
            ) % MODULO_UNICODE

        etapas.append({
            **etapas_arvore[i],
            "caractere": caractere,
            "codigo_original": codigo_original,
            "k_pre": chaves_pre[i],
            "k_pos": chaves_pos[i],
            "deslocamento": deslocamento,
            "codigo_resultante": codigo_resultante,
            "caractere_resultante": converter_caractere(codigo_resultante)
        })

    if modo == "cifrar":
        resultado = cifrar(texto, seed)
    else:
        resultado = decifrar(texto, seed)

    return {
        "modo": modo,
        "seed": seed,
        "texto": texto,
        "total_etapas": len(etapas),
        "resultado": resultado,
        "etapas": etapas
    }

