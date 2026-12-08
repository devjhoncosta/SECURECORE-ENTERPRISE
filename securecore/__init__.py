"""Pacote principal do SecureCore Enterprise."""

from flask import Flask
from .routes import rotas


def criar_app():
    app = Flask(__name__)

    app.register_blueprint(rotas)

    return app
