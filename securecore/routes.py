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