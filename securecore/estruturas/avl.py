class NoAVL:
    def __init__(self, chave):
        self.chave = chave
        self.esquerda = None
        self.direita = None
        self.altura = 1

class ArvoreAVL:
    def __init__(self):
        self.raiz = None

    def _altura(self, no):
        if no is None:
            return 0
        return no.altura

    def _atualizar_altura(self, no):
        no.altura = 1 + max(
            self._altura(no.esquerda),
            self._altura(no.direita)
        )

    def _fator_balanceamento(self, no):
        if no is None:
            return 0

        return self._altura(no.esquerda) - self._altura(no.direita)