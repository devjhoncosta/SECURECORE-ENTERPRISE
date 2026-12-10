from datetime import datetime

from .estruturas.rubro_negra import ArvoreRubroNegra
from .estruturas.heap import HeapMinimo
from .estruturas.hash_aberto import TabelaHash
from .crypto import cifrar, decifrar, simular


# Gerenciamento das operações do sistema #
class SistemaSecureCore:
    def __init__(self):
        self.filiais = TabelaHash()
        self.historico = ArvoreRubroNegra()
        self.fila = HeapMinimo()
        self.proximo_id = 1

    # Cadastro e atualização de filiais #
    def cadastrar_filial(self, codigo, nome, seed):
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("Código da filial inválido.")

        filial = self.filiais.buscar(codigo)

        if filial is not None:
            if filial["seed"] != seed and self.filial_na_fila(codigo):
                raise ValueError("A filial possui mensagens pendentes na fila.")

        self.filiais.inserir(codigo, nome, seed)

        return self.filiais.buscar(codigo)

    # Consulta de uma filial #
    def buscar_filial(self, codigo):
        if not isinstance(codigo, str) or not codigo.strip():
            raise ValueError("Código da filial inválido.")

        filial = self.filiais.buscar(codigo)

        if filial is None:
            raise LookupError("Filial não encontrada.")

        return filial

    # Listagem das filiais #
    def listar_filiais(self):
        return self.filiais.listar()

     # Remoção de uma filial #
    def remover_filial(self, codigo):
        self.buscar_filial(codigo)

        if self.filial_na_fila(codigo):
            raise ValueError("A filial possui mensagens pendentes na fila.")

        return self.filiais.remover(codigo)
    
    # Processamento de mensagens #
    def processar_mensagem(self, texto, modo, codigo_filial):
        filial = self.buscar_filial(codigo_filial)
        seed = filial["seed"]

        if modo == "cifrar":
            resultado = cifrar(texto, seed)

        elif modo == "decifrar":
            resultado = decifrar(texto, seed)

        else:
            raise ValueError("Modo de processamento inválido.")

        registro = {
            "id": self.proximo_id,
            "data_hora": datetime.now().strftime("%d/%m/%Y %H:%M:%S"),
            "texto": texto,
            "modo": modo,
            "filial": filial["codigo"],
            "seed": seed,
            "resultado": resultado
        }

        self.historico.inserir(self.proximo_id, registro)

        self.proximo_id += 1

        return registro
    
    # Listagem do histórico #
    def listar_historico(self):
        return self.historico.em_ordem()

    # Busca de um registro pelo ID #
    def buscar_registro(self, id_registro):
        no = self.historico.buscar(id_registro)

        if no is None:
            raise LookupError("Registro não encontrado.")

        return no.dados

    # Consulta do histórico por intervalo #
    def consultar_historico(self, inicio, fim):
        if inicio > fim:
            raise ValueError("Intervalo inválido.")

        return self.historico.consultar_intervalo(inicio, fim)
    
    # Adiciona uma mensagem à fila #
    def adicionar_fila(self, texto, modo, codigo_filial, prioridade):
        filial = self.buscar_filial(codigo_filial)

        if modo == "cifrar":
            cifrar(texto, filial["seed"])

        elif modo == "decifrar":
            decifrar(texto, filial["seed"])

        else:
            raise ValueError("Modo de processamento inválido.")

        mensagem = {
            "texto": texto,
            "modo": modo,
            "filial": codigo_filial
        }

        self.fila.inserir(mensagem, prioridade)

        return mensagem
    
    # Listagem das mensagens na fila #
    def listar_fila(self):
        return self.fila.elementos

    # Processamento da próxima mensagem #
    def processar_proxima(self):
        elemento = self.fila.peek()

        if elemento is None:
            return None

        mensagem = elemento["dados"]

        resultado = self.processar_mensagem(
            mensagem["texto"],
            mensagem["modo"],
            mensagem["filial"]
        )

        self.fila.remover()

        return resultado

    # Processamento de todas as mensagens #
    def processar_todas(self):
        resultados = []

        while self.fila.peek() is not None:
            resultados.append(self.processar_proxima())

        return resultados
    
    # Verifica mensagens pendentes de uma filial #
    def filial_na_fila(self, codigo):
        for elemento in self.fila.elementos:
            if elemento["dados"]["filial"] == codigo:
                return True

        return False
    
    # Simulação do processamento #
    def simular_mensagem(self, texto, modo, codigo_filial):
        filial = self.buscar_filial(codigo_filial)

        return simular(texto, filial["seed"], modo)
    
    # Visualização da tabela hash #
    def visualizar_hash(self):
        estados = {
            0: "vazio",
            1: "ocupado",
            2: "removido"
        }

        return {
            "capacidade": self.filiais.capacidade,
            "quantidade": self.filiais.quantidade,
            "fator_carga": self.filiais.fator_carga(),
            "posicoes": [
                {
                    "indice": indice,
                    "estado": estados[estado],
                    "filial": self.filiais.tabela[indice]
                }
                for indice, estado in enumerate(self.filiais.estados)
            ]
        }