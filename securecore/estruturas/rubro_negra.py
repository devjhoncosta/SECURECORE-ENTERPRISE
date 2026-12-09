VERMELHO = "vermelho"
PRETO = "preto"


class NoRubroNegra:
    def __init__(self, chave, dados=None, cor=VERMELHO):
        self.chave = chave
        self.dados = dados
        self.cor = cor
        self.esquerda = None
        self.direita = None
        self.pai = None


class ArvoreRubroNegra:
    def __init__(self):
        self.nil = NoRubroNegra(None, cor=PRETO)
        self.nil.esquerda = self.nil
        self.nil.direita = self.nil
        self.nil.pai = self.nil
        self.raiz = self.nil

        