import os

from flask import Flask, jsonify

from app.extensions import db, jwt


def create_app():
    app = Flask(__name__)

    app.json.ensure_ascii = False

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ads.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    app.config["JWT_SECRET_KEY"] = os.getenv(
        "JWT_SECRET_KEY",
        "secret-key-for-development"
    )

    db.init_app(app)
    jwt.init_app(app)

    from app.auth.routes import auth_bp
    from app.ads.routes import ads_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(ads_bp)

    register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app


def register_error_handlers(app):
    @app.errorhandler(404)
    def route_not_found(error):
        return jsonify({
            "error": "Маршрут не найден"
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            "error": "Метод запроса не поддерживается"
        }), 405

    @app.errorhandler(500)
    def server_error(error):
        return jsonify({
            "error": "Внутренняя ошибка сервера"
        }), 500