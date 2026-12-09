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

    # Rotação à esquerda #
    def _rotacao_esquerda(self, no):
        nova_raiz = no.direita
        no.direita = nova_raiz.esquerda

        if nova_raiz.esquerda is not self.nil:
            nova_raiz.esquerda.pai = no

        nova_raiz.pai = no.pai

        if no.pai is self.nil:
            self.raiz = nova_raiz
        elif no is no.pai.esquerda:
            no.pai.esquerda = nova_raiz
        else:
            no.pai.direita = nova_raiz

        nova_raiz.esquerda = no
        no.pai = nova_raiz

    # Rotação à direita #
    def _rotacao_direita(self, no):
        nova_raiz = no.esquerda
        no.esquerda = nova_raiz.direita

        if nova_raiz.direita is not self.nil:
            nova_raiz.direita.pai = no

        nova_raiz.pai = no.pai

        if no.pai is self.nil:
            self.raiz = nova_raiz
        elif no is no.pai.direita:
            no.pai.direita = nova_raiz
        else:
            no.pai.esquerda = nova_raiz

        nova_raiz.direita = no
        no.pai = nova_raiz

    # Inserção de um novo registro #
    def inserir(self, chave, dados=None):
        novo = NoRubroNegra(chave, dados)
        novo.esquerda = self.nil
        novo.direita = self.nil

        pai = self.nil
        atual = self.raiz

        while atual is not self.nil:
            pai = atual

            if chave < atual.chave:
                atual = atual.esquerda
            elif chave > atual.chave:
                atual = atual.direita
            else:
                atual.dados = dados
                return

        novo.pai = pai

        if pai is self.nil:
            self.raiz = novo
        elif chave < pai.chave:
            pai.esquerda = novo
        else:
            pai.direita = novo

        self._corrigir_insercao(novo)

    # Balanceamento após a inserção
    def _corrigir_insercao(self, no):
        while no.pai.cor == VERMELHO:

            if no.pai is no.pai.pai.esquerda:
                tio = no.pai.pai.direita

                # Caso 1: tio vermelho
                if tio.cor == VERMELHO:
                    no.pai.cor = PRETO
                    tio.cor = PRETO
                    no.pai.pai.cor = VERMELHO
                    no = no.pai.pai

                else:
                    # Caso 2: formação triangular
                    if no is no.pai.direita:
                        no = no.pai
                        self._rotacao_esquerda(no)

                    # Caso 3: formação linear
                    no.pai.cor = PRETO
                    no.pai.pai.cor = VERMELHO
                    self._rotacao_direita(no.pai.pai)

            else:
                tio = no.pai.pai.esquerda

                # Caso 1 espelhado
                if tio.cor == VERMELHO:
                    no.pai.cor = PRETO
                    tio.cor = PRETO
                    no.pai.pai.cor = VERMELHO
                    no = no.pai.pai

                else:
                    # Caso 2 espelhado
                    if no is no.pai.esquerda:
                        no = no.pai
                        self._rotacao_direita(no)

                    # Caso 3 espelhado
                    no.pai.cor = PRETO
                    no.pai.pai.cor = VERMELHO
                    self._rotacao_esquerda(no.pai.pai)

        self.raiz.cor = PRETO

    # Busca de um registro pelo ID #
    def buscar(self, chave):
        atual = self.raiz

        while atual is not self.nil:
            if chave == atual.chave:
                return atual
            elif chave < atual.chave:
                atual = atual.esquerda
            else:
                atual = atual.direita

        return None
    
    # Listagem dos registros em ordem #
    def em_ordem(self):
        resultado = []
        self._em_ordem(self.raiz, resultado)
        return resultado

    def _em_ordem(self, no, resultado):
        if no is not self.nil:
            self._em_ordem(no.esquerda, resultado)
            resultado.append(no.dados)
            self._em_ordem(no.direita, resultado)

    # Consulta por intervalo de IDs #
    def consultar_intervalo(self, inicio, fim):
        resultado = []
        self._consultar_intervalo(self.raiz, inicio, fim, resultado)
        return resultado

    def _consultar_intervalo(self, no, inicio, fim, resultado):
        if no is self.nil:
            return

        if no.chave > inicio:
            self._consultar_intervalo(
                no.esquerda, inicio, fim, resultado
            )

        if inicio <= no.chave <= fim:
            resultado.append(no.dados)

        if no.chave < fim:
            self._consultar_intervalo(
                no.direita, inicio, fim, resultado
            )

    # Validação das propriedades da Rubro-Negra #
    def validar_propriedades(self):
        if self.nil.cor != PRETO:
            return False

        if self.raiz.cor != PRETO:
            return False

        return self._validar_propriedades(self.raiz) != -1

    def _validar_propriedades(self, no):
        if no is self.nil:
            return 1

        if no.cor not in (VERMELHO, PRETO):
            return -1

        if no.cor == VERMELHO:
            if no.esquerda.cor == VERMELHO:
                return -1

            if no.direita.cor == VERMELHO:
                return -1

        esquerda = self._validar_propriedades(no.esquerda)
        direita = self._validar_propriedades(no.direita)

        if esquerda == -1 or direita == -1:
            return -1

        if esquerda != direita:
            return -1

        return esquerda + (1 if no.cor == PRETO else 0)