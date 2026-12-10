VAZIO = 0
OCUPADO = 1
REMOVIDO = 2


class TabelaHash:
    def __init__(self, capacidade=11):
        self.capacidade = capacidade
        self.quantidade = 0
        self.tabela = [None] * capacidade
        self.estados = [VAZIO] * capacidade