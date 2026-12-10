VAZIO = 0
OCUPADO = 1
REMOVIDO = 2


class TabelaHash:
    def __init__(self, capacidade=11):
        self.capacidade = capacidade
        self.quantidade = 0
        self.tabela = [None] * capacidade
        self.estados = [VAZIO] * capacidade

    # Calcula o índice de uma chave
    def _hash(self, codigo):
        valor = 0

        for caractere in codigo:
            valor = (valor * 31 + ord(caractere)) % self.capacidade

        return valor