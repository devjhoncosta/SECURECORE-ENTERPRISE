"""Pacote principal do SecureCore Enterprise."""
from flask import Flask


def criar_app():
    app = Flask(__name__)

    @app.route("/")
    def inicio():
        return "Bem-vindo ao SecureCore Enterprise!"

    return app
