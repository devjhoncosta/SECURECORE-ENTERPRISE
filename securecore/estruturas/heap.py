class HeapMinimo:
    def __init__(self):
        self.elementos = []
        self.contador = 0

    # Índice do pai #
    def _pai(self, indice):
        return (indice - 1) // 2

    # Índice do filho esquerdo #
    def _esquerda(self, indice):
        return 2 * indice + 1

    # Índice do filho direito #
    def _direita(self, indice):
        return 2 * indice + 2
    
    # Comparação por prioridade e ordem de chegada
    def _menor(self, primeiro, segundo):
        return (
            primeiro["prioridade"], primeiro["ordem"]
        ) < (
            segundo["prioridade"], segundo["ordem"]
        )

    # Inserção de uma mensagem
    def inserir(self, dados, prioridade):
        if type(prioridade) is not int or not 1 <= prioridade <= 5:
            raise ValueError("A prioridade deve ser entre 1 e 5.")

        elemento = {
            "dados": dados,
            "prioridade": prioridade,
            "ordem": self.contador
        }

        self.contador += 1
        self.elementos.append(elemento)
        self._subir(len(self.elementos) - 1)

    # Subida de um elemento
    def _subir(self, indice):
        while indice > 0:
            pai = self._pai(indice)

            if not self._menor(
                self.elementos[indice],
                self.elementos[pai]
            ):
                break

            self.elementos[indice], self.elementos[pai] = (
                self.elementos[pai], self.elementos[indice]
            )

            indice = pai

    # Consulta da próxima mensagem
    def peek(self):
        if not self.elementos:
            return None

        return self.elementos[0]

    # Remoção da mensagem prioritária
    def remover(self):
        if not self.elementos:
            return None

        primeiro = self.elementos[0]
        ultimo = self.elementos.pop()

        if self.elementos:
            self.elementos[0] = ultimo
            self._descer(0)

        return primeiro

    # Descida de um elemento
    def _descer(self, indice):
        tamanho = len(self.elementos)

        while True:
            menor = indice
            esquerda = self._esquerda(indice)
            direita = self._direita(indice)

            if esquerda < tamanho and self._menor(
                self.elementos[esquerda],
                self.elementos[menor]
            ):
                menor = esquerda

            if direita < tamanho and self._menor(
                self.elementos[direita],
                self.elementos[menor]
            ):
                menor = direita

            if menor == indice:
                break

            self.elementos[indice], self.elementos[menor] = (
                self.elementos[menor], self.elementos[indice]
            )

            indice = menor

    # Construção do Heap a partir de uma lista
    def heapify(self, mensagens):
        elementos = []

        for ordem, (dados, prioridade) in enumerate(mensagens):
            if type(prioridade) is not int or not 1 <= prioridade <= 5:
                raise ValueError("A prioridade deve ser entre 1 e 5.")

            elementos.append({
                "dados": dados,
                "prioridade": prioridade,
                "ordem": ordem
            })

        self.elementos = elementos
        self.contador = len(elementos)

        for indice in range(len(self.elementos) // 2 - 1, -1, -1):
            self._descer(indice)

    # Validação das propriedades do Heap
    def validar_propriedades(self):
        for indice in range(1, len(self.elementos)):
            pai = self._pai(indice)

            if self._menor(
                self.elementos[indice],
                self.elementos[pai]
            ):
                return False

        return True