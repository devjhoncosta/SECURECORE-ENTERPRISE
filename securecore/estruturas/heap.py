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