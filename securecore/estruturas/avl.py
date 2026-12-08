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
    
    # Rotações #
    def _rotacao_direita(self, no):
        nova_raiz = no.esquerda
        temporario = nova_raiz.direita

        nova_raiz.direita = no
        no.esquerda = temporario

        self._atualizar_altura(no)
        self._atualizar_altura(nova_raiz)

        return nova_raiz

    def _rotacao_esquerda(self, no):
        nova_raiz = no.direita
        temporario = nova_raiz.esquerda

        nova_raiz.esquerda = no
        no.direita = temporario

        self._atualizar_altura(no)
        self._atualizar_altura(nova_raiz)

        return nova_raiz
    
    # Rotações duplas #
    def _rotacao_esquerda_direita(self, no):
        no.esquerda = self._rotacao_esquerda(no.esquerda)
        return self._rotacao_direita(no)

    def _rotacao_direita_esquerda(self, no):
        no.direita = self._rotacao_direita(no.direita)
        return self._rotacao_esquerda(no)
    