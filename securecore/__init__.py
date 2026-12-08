"""Pacote principal do SecureCore Enterprise."""
from flask import Flask


def criar_app():
    app = Flask(__name__)

    return app
