# Exportação de mensagens em TXT #
def exportar_txt(texto):
    if not isinstance(texto, str) or not texto:
        raise ValueError("Mensagem inválida.")

    return texto.encode("utf-8")


# Importação de mensagens em TXT #
def importar_txt(conteudo):
    try:
        texto = conteudo.decode("utf-8-sig")

    except UnicodeError:
        raise ValueError("O arquivo possui uma codificação inválida.")

    if not texto.strip():
        raise ValueError("O arquivo está vazio.")

    return texto

# Caracteres especiais do formato BAT #
ESCAPES_BAT = {
    "^": "^^",
    "&": "^&",
    "|": "^|",
    "<": "^<",
    ">": "^>",
    "%": "%%",
    "(": "^(",
    ")": "^)"
}


# Exportação de mensagens em BAT #
def exportar_bat(texto):
    if not isinstance(texto, str) or not texto:
        raise ValueError("Mensagem inválida.")

    if "\n" in texto or "\r" in texto or "\x00" in texto:
        raise ValueError("Mensagem incompatível com o formato BAT.")

    mensagem = "".join(
        ESCAPES_BAT.get(caractere, caractere)
        for caractere in texto
    )

    conteudo = (
        "@echo off\r\n"
        "setlocal DisableDelayedExpansion\r\n"
        f"echo({mensagem}\r\n"
    )

    return conteudo.encode("utf-8")


# Importação de mensagens em BAT #
def importar_bat(conteudo):
    texto = importar_txt(conteudo)

    linhas = texto.splitlines()

    if (
        len(linhas) != 3
        or linhas[0] != "@echo off"
        or linhas[1] != "setlocal DisableDelayedExpansion"
        or not linhas[2].startswith("echo(")
    ):
        raise ValueError("Formato BAT inválido.")

    mensagem = linhas[2][5:]

    escapes_inversos = {
        valor: chave
        for chave, valor in ESCAPES_BAT.items()
    }

    resultado = []
    indice = 0

    while indice < len(mensagem):
        trecho = mensagem[indice:indice + 2]

        if trecho in escapes_inversos:
            resultado.append(escapes_inversos[trecho])
            indice += 2

        else:
            resultado.append(mensagem[indice])
            indice += 1

    mensagem = "".join(resultado)

    if not mensagem:
        raise ValueError("O arquivo está vazio.")

    return mensagem

# Caracteres especiais do formato BAT #
ESCAPES_BAT = {
    "^": "^^",
    "&": "^&",
    "|": "^|",
    "<": "^<",
    ">": "^>",
    "%": "%%",
    "(": "^(",
    ")": "^)"
}


# Exportação de mensagens em BAT #
def exportar_bat(texto):
    if not isinstance(texto, str) or not texto:
        raise ValueError("Mensagem inválida.")

    if "\n" in texto or "\r" in texto or "\x00" in texto:
        raise ValueError("Mensagem incompatível com o formato BAT.")

    mensagem = "".join(
        ESCAPES_BAT.get(caractere, caractere)
        for caractere in texto
    )

    conteudo = (
        "@echo off\r\n"
        "setlocal DisableDelayedExpansion\r\n"
        f"echo({mensagem}\r\n"
    )

    return conteudo.encode("utf-8")


# Importação de mensagens em BAT #
def importar_bat(conteudo):
    texto = importar_txt(conteudo)

    linhas = texto.splitlines()

    if (
        len(linhas) != 3
        or linhas[0] != "@echo off"
        or linhas[1] != "setlocal DisableDelayedExpansion"
        or not linhas[2].startswith("echo(")
    ):
        raise ValueError("Formato BAT inválido.")

    mensagem = linhas[2][5:]

    escapes_inversos = {
        valor: chave
        for chave, valor in ESCAPES_BAT.items()
    }

    resultado = []
    indice = 0

    while indice < len(mensagem):
        trecho = mensagem[indice:indice + 2]

        if trecho in escapes_inversos:
            resultado.append(escapes_inversos[trecho])
            indice += 2

        else:
            resultado.append(mensagem[indice])
            indice += 1

    mensagem = "".join(resultado)

    if not mensagem:
        raise ValueError("O arquivo está vazio.")

    return mensagem