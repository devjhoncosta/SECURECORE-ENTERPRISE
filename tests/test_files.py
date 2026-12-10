import pytest

from securecore.files import (
    exportar_txt,
    importar_txt,
    exportar_bat,
    importar_bat
)


# Teste de exportação TXT #
def test_exportar_txt():
    resultado = exportar_txt("AVL!")

    assert resultado == b"AVL!"


# Teste de importação TXT #
def test_importar_txt():
    resultado = importar_txt(b"AVL!")

    assert resultado == "AVL!"


# Teste de caracteres acentuados #
def test_txt_acentos():
    texto = "Olá, mensagem de teste!"

    assert importar_txt(exportar_txt(texto)) == texto


# Teste de arquivo TXT vazio #
def test_txt_vazio():
    with pytest.raises(ValueError):
        importar_txt(b"")


# Teste de codificação inválida #
def test_txt_invalido():
    with pytest.raises(ValueError):
        importar_txt(b"\xff")


# Teste de exportação BAT #
def test_exportar_bat():
    resultado = exportar_bat("AVL!")

    assert resultado.startswith(b"@echo off")
    assert b"echo(AVL!" in resultado


# Teste de importação BAT #
def test_importar_bat():
    texto = "xLTCh8KccQ=="

    assert importar_bat(exportar_bat(texto)) == texto


# Teste de caracteres especiais #
def test_bat_caracteres_especiais():
    texto = "A&B|C<D>E^F%G(H)"

    assert importar_bat(exportar_bat(texto)) == texto


# Teste de formato BAT inválido #
def test_bat_invalido():
    with pytest.raises(ValueError):
        importar_bat(b"Arquivo invalido")


# Teste de mensagem BAT vazia #
def test_bat_vazio():
    with pytest.raises(ValueError):
        exportar_bat("")


# Teste de mensagem com quebra de linha #
def test_bat_multiplas_linhas():
    with pytest.raises(ValueError):
        exportar_bat("Linha 1\nLinha 2")