from io import BytesIO

from flask import Blueprint, render_template, request, jsonify, send_file

from .services import SistemaSecureCore
from .files import exportar_txt, exportar_bat, importar_txt, importar_bat

rotas = Blueprint("principal", __name__)

sistema = SistemaSecureCore()


# Página inicial #
@rotas.route("/")
def inicio():
    return render_template("index.html")

# Processamento de mensagens #
@rotas.route("/api/processar", methods=["POST"])
def processar():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({"erro": "Dados inválidos."}), 400

    try:
        resultado = sistema.processar_mensagem(
            dados.get("texto"),
            dados.get("modo"),
            dados.get("filial")
        )

        return jsonify(resultado), 200

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

    except LookupError as erro:
        return jsonify({"erro": str(erro)}), 404
    
# Simulação da criptografia #
@rotas.route("/api/simular", methods=["POST"])
def simular_criptografia():
    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({"erro": "Dados inválidos."}), 400

    try:
        resultado = sistema.simular_mensagem(
            dados.get("texto"),
            dados.get("modo"),
            dados.get("filial")
        )

        return jsonify(resultado), 200

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

    except LookupError as erro:
        return jsonify({"erro": str(erro)}), 404
    
# Listagem e cadastro de filiais #
@rotas.route("/api/filiais", methods=["GET", "POST"])
def gerenciar_filiais():
    if request.method == "GET":
        return jsonify(sistema.listar_filiais()), 200

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({"erro": "Dados inválidos."}), 400

    try:
        filial = sistema.cadastrar_filial(
            dados.get("codigo"),
            dados.get("nome"),
            dados.get("seed")
        )

        return jsonify(filial), 200

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400


# Consulta e remoção de uma filial #
@rotas.route("/api/filiais/<codigo>", methods=["GET", "DELETE"])
def gerenciar_filial(codigo):
    try:
        if request.method == "GET":
            return jsonify(sistema.buscar_filial(codigo)), 200

        sistema.remover_filial(codigo)

        return jsonify({
            "mensagem": "Filial removida com sucesso."
        }), 200

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

    except LookupError as erro:
        return jsonify({"erro": str(erro)}), 404
    
# Listagem e filtro do histórico #
@rotas.route("/api/historico", methods=["GET"])
def listar_historico():
    inicio = request.args.get("de")
    fim = request.args.get("ate")

    try:
        if inicio is None and fim is None:
            return jsonify(sistema.listar_historico()), 200

        if inicio is None or fim is None:
            raise ValueError("Informe o início e o fim do intervalo.")

        inicio = int(inicio)
        fim = int(fim)

        if inicio < 1 or fim < 1:
            raise ValueError("Os IDs devem ser positivos.")

        resultado = sistema.consultar_historico(inicio, fim)

        return jsonify(resultado), 200

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

# Consulta de um registro específico #
@rotas.route("/api/historico/<int:id_registro>", methods=["GET"])
def consultar_registro(id_registro):
    try:
        registro = sistema.buscar_registro(id_registro)

        return jsonify(registro), 200

    except LookupError as erro:
        return jsonify({"erro": str(erro)}), 404
    
# Listagem e cadastro de mensagens na fila #
@rotas.route("/api/fila", methods=["GET", "POST"])
def gerenciar_fila():
    if request.method == "GET":
        return jsonify(sistema.listar_fila()), 200

    dados = request.get_json(silent=True)

    if not isinstance(dados, dict):
        return jsonify({"erro": "Dados inválidos."}), 400

    try:
        mensagem = sistema.adicionar_fila(
            dados.get("texto"),
            dados.get("modo"),
            dados.get("filial"),
            dados.get("prioridade")
        )

        return jsonify(mensagem), 200

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

    except LookupError as erro:
        return jsonify({"erro": str(erro)}), 404


# Processamento das mensagens da fila #
@rotas.route("/api/fila/processar", methods=["POST"])
def processar_fila():
    try:
        if request.args.get("todos") == "1":
            return jsonify(sistema.processar_todas()), 200

        resultado = sistema.processar_proxima()

        if resultado is None:
            return jsonify({"erro": "A fila está vazia."}), 400

        return jsonify(resultado), 200

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

    except LookupError as erro:
        return jsonify({"erro": str(erro)}), 404
    
# Exportação de registros do histórico #
@rotas.route("/api/historico/<int:id_registro>/exportar", methods=["GET"])
def exportar_registro(id_registro):
    formato = request.args.get("formato", "txt").lower()

    try:
        registro = sistema.buscar_registro(id_registro)
        texto = registro["resultado"]

        if formato == "txt":
            conteudo = exportar_txt(texto)

        elif formato == "bat":
            conteudo = exportar_bat(texto)

        else:
            raise ValueError("Formato de arquivo inválido.")

        return send_file(
            BytesIO(conteudo),
            mimetype="application/octet-stream",
            as_attachment=True,
            download_name=f"mensagem_{id_registro}.{formato}"
        )

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400

    except LookupError as erro:
        return jsonify({"erro": str(erro)}), 404
    
# Importação de mensagens por arquivo #
@rotas.route("/api/importar", methods=["POST"])
def importar_arquivo():
    arquivo = request.files.get("arquivo")

    if arquivo is None or not arquivo.filename:
        return jsonify({"erro": "Selecione um arquivo."}), 400

    nome = arquivo.filename.lower()
    conteudo = arquivo.read(8193)

    if len(conteudo) > 8192:
        return jsonify({"erro": "Arquivo muito grande."}), 400

    try:
        if nome.endswith(".txt"):
            texto = importar_txt(conteudo)

        elif nome.endswith(".bat"):
            texto = importar_bat(conteudo)

        else:
            raise ValueError("Formato de arquivo não permitido.")

        return jsonify({"texto": texto}), 200

    except ValueError as erro:
        return jsonify({"erro": str(erro)}), 400
    
    # Visualização da tabela hash #
@rotas.route("/api/filiais/hash", methods=["GET"])
def visualizar_hash():
    return jsonify(sistema.visualizar_hash()), 200