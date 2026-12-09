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