"""Pacote principal do SecureCore Enterprise."""

from flask import Flask, jsonify

from .routes import rotas


def criar_app():
    app = Flask(__name__)

    app.register_blueprint(rotas)

    # Tratamento de rota inexistente #
    @app.errorhandler(404)
    def pagina_nao_encontrada(erro):
        return jsonify({
            "erro": "Recurso não encontrado."
        }), 404

    # Tratamento de método não permitido #
    @app.errorhandler(405)
    def metodo_nao_permitido(erro):
        return jsonify({
            "erro": "Método não permitido."
        }), 405

    # Tratamento de erro interno #
    @app.errorhandler(500)
    def erro_interno(erro):
        return jsonify({
            "erro": "Erro interno do servidor."
        }), 500

    return app
