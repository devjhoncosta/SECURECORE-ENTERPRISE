VAZIO = 0
OCUPADO = 1
REMOVIDO = 2


class TabelaHash:
    def __init__(self, capacidade=11):
        if type(capacidade) is not int or capacidade <= 0:
            raise ValueError("Capacidade inválida.")

        self.capacidade = capacidade
        self.quantidade = 0
        self.tabela = [None] * capacidade
        self.estados = [VAZIO] * capacidade

        self.inserir("MATRIZ", "Matriz", 2026)

    # Calcula o índice de uma chave
    def _hash(self, codigo):
        valor = 0

        for caractere in codigo:
            valor = (valor * 31 + ord(caractere)) % self.capacidade

        return valor
    
    # Localiza uma posição para a chave
    def _localizar(self, codigo):
        indice = self._hash(codigo)
        primeiro_removido = None

        for _ in range(self.capacidade):
            estado = self.estados[indice]

            if estado == VAZIO:
                if primeiro_removido is not None:
                    return primeiro_removido, False

                return indice, False

            if estado == REMOVIDO:
                if primeiro_removido is None:
                    primeiro_removido = indice

            elif self.tabela[indice]["codigo"] == codigo:
                return indice, True

            indice = (indice + 1) % self.capacidade

        return primeiro_removido, False

    # Inserção e atualização de filiais
    def inserir(self, codigo, nome, seed):
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("Código da filial inválido.")

        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("Nome da filial inválido.")

        if type(seed) is not int or not 1 <= seed <= 10006:
            raise ValueError("A seed deve estar entre 1 e 10006.")
        
        if codigo == "MATRIZ" and seed != 2026:
            raise ValueError("A seed da MATRIZ deve ser 2026.")

        indice, encontrado = self._localizar(codigo)

        if not encontrado:
            if (self.quantidade + 1) / self.capacidade > 0.7:
                self._redimensionar()
                indice, encontrado = self._localizar(codigo)

        if indice is None:
            raise ValueError("Tabela Hash cheia.")

        self.tabela[indice] = {
            "codigo": codigo,
            "nome": nome,
            "seed": seed
        }

        self.estados[indice] = OCUPADO

        if not encontrado:
            self.quantidade += 1

    # Busca de uma filial pelo código #
    def buscar(self, codigo):
        indice, encontrado = self._localizar(codigo)

        if encontrado:
            return self.tabela[indice].copy()

        return None
    
    # Remoção de uma filial #
    def remover(self, codigo):
        if codigo == "MATRIZ":
            raise ValueError("A filial MATRIZ não pode ser removida.")

        indice, encontrado = self._localizar(codigo)

        if not encontrado:
            return False

        self.tabela[indice] = None
        self.estados[indice] = REMOVIDO
        self.quantidade -= 1

        return True
    
    # Calcula o fator de carga #
    def fator_carga(self):
        return self.quantidade / self.capacidade
    
    # Redimensionamento da tabela #
    def _redimensionar(self):
        tabela_antiga = self.tabela
        estados_antigos = self.estados

        self.capacidade = self.capacidade * 2 + 1
        self.quantidade = 0
        self.tabela = [None] * self.capacidade
        self.estados = [VAZIO] * self.capacidade

        for indice, estado in enumerate(estados_antigos):
            if estado == OCUPADO:
                filial = tabela_antiga[indice]

                self.inserir(
                    filial["codigo"],
                    filial["nome"],
                    filial["seed"]
                )

    # Listagem das filiais cadastradas #
    def listar(self):
        filiais = []

        for indice, estado in enumerate(self.estados):
            if estado == OCUPADO:
                filiais.append(self.tabela[indice].copy())

        return filiais