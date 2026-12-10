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