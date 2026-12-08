from flask import Blueprint, render_template

rotas = Blueprint("principal", __name__)


@rotas.route("/")
def inicio():
    return render_template("index.html")
