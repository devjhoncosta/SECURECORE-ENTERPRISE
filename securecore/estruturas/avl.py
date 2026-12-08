class NoAVL:
    def __init__(self, chave):
        self.chave = chave
        self.esquerda = None
        self.direita = None
        self.altura = 1

class ArvoreAVL:
    def __init__(self):
        self.raiz = None
        self.rotacoes = []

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
    
    # Inserção de uma chave
    def inserir(self, chave):
        self.rotacoes = []
        self.raiz = self._inserir(self.raiz, chave)

    def _inserir(self, no, chave):
        if no is None:
            return NoAVL(chave)

        if chave < no.chave:
            no.esquerda = self._inserir(no.esquerda, chave)

        elif chave > no.chave:
            no.direita = self._inserir(no.direita, chave)

        else:
            return no

        self._atualizar_altura(no)

        fator = self._fator_balanceamento(no)

        # Caso LL
        if fator > 1 and chave < no.esquerda.chave:
            nova_raiz = self._rotacao_direita(no)
            self._registrar_rotacao("LL", no, nova_raiz)
            return nova_raiz

        # Caso RR
        if fator < -1 and chave > no.direita.chave:
            nova_raiz = self._rotacao_esquerda(no)
            self._registrar_rotacao("RR", no, nova_raiz)
            return nova_raiz

        # Caso LR
        if fator > 1 and chave > no.esquerda.chave:
            nova_raiz = self._rotacao_esquerda_direita(no)
            self._registrar_rotacao("LR", no, nova_raiz)
            return nova_raiz

        # Caso RL
        if fator < -1 and chave < no.direita.chave:
            nova_raiz = self._rotacao_direita_esquerda(no)
            self._registrar_rotacao("RL", no, nova_raiz)
            return nova_raiz

        return no
    
    # Busca de uma chave
    def buscar(self, chave):
        atual = self.raiz

        while atual is not None:
            if chave == atual.chave:
                return atual

            elif chave < atual.chave:
                atual = atual.esquerda

            else:
                atual = atual.direita

        return None
    
    # Percurso em ordem #
    def em_ordem(self):
        resultado = []
        self._em_ordem(self.raiz, resultado)
        return resultado

    def _em_ordem(self, no, resultado):
        if no is not None:
            self._em_ordem(no.esquerda, resultado)
            resultado.append(no.chave)
            self._em_ordem(no.direita, resultado)
            
    # Percurso em pré-ordem #
    def pre_ordem(self):
        resultado = []
        self._pre_ordem(self.raiz, resultado)
        return resultado

    def _pre_ordem(self, no, resultado):
        if no is not None:
            resultado.append(no.chave)
            self._pre_ordem(no.esquerda, resultado)
            self._pre_ordem(no.direita, resultado)

    # Percurso em pós-ordem #
    def pos_ordem(self):
        resultado = []
        self._pos_ordem(self.raiz, resultado)
        return resultado

    def _pos_ordem(self, no, resultado):
        if no is not None:
            self._pos_ordem(no.esquerda, resultado)
            self._pos_ordem(no.direita, resultado)
            resultado.append(no.chave)

    # Altura total da árvore #
    def altura(self):
        return self._altura(self.raiz)
    
    # Validação do balanceamento #
    def validar_balanceamento(self):
        return self._validar_balanceamento(self.raiz) != -1

    def _validar_balanceamento(self, no):
        if no is None:
            return 0

        esquerda = self._validar_balanceamento(no.esquerda)
        direita = self._validar_balanceamento(no.direita)

        if esquerda == -1 or direita == -1:
            return -1

        if abs(esquerda - direita) > 1:
            return -1

        return 1 + max(esquerda, direita)
    
    # Registro das rotações #
    def _registrar_rotacao(self, tipo, no, nova_raiz):
        self.rotacoes.append({
            "tipo": tipo,
            "no": no.chave,
            "nova_raiz": nova_raiz.chave
        })