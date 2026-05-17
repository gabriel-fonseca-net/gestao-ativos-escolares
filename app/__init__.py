from flask import Flask


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config["SECRET_KEY"] = "troque-isso-em-producao"

    @app.route("/")
    def index():
        return "<h1>Sistema de Gestão de Ativos Escolares</h1><p>Funcionando!</p>"

    return app