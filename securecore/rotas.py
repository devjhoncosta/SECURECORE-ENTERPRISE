from flask import Blueprint

rotas = Blueprint("principal", __name__)


@rotas.route("/")
def inicio():
    return "Bem-vindo ao SecureCore Enterprise!"