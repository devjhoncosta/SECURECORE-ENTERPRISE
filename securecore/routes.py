from flask import Blueprint, render_template, request, jsonify

from .services import SistemaSecureCore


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