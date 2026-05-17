from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from flask_login import LoginManager

db = SQLAlchemy()
csrf = CSRFProtect()
login_manager = LoginManager()


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config["SECRET_KEY"] = "troque-isso-em-producao"
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///gestao_ativos.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "main.login"
    login_manager.login_message = "Faça login para acessar o sistema."
    login_manager.login_message_category = "erro"

    from app import models
    from app.routes import bp

    @login_manager.user_loader
    def load_user(user_id):
        return models.Usuario.query.get(int(user_id))

    app.register_blueprint(bp)

    with app.app_context():
        db.create_all()

    return app
