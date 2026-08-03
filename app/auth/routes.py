from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token

from app.extensions import db
from app.models import User


auth_bp = Blueprint(
    "auth",
    __name__,
    url_prefix="/auth"
)


@auth_bp.post("/register")
def register():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Тело запроса должно содержать JSON"
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not email.strip():
        return jsonify({
            "error": "Необходимо указать почту"
        }), 400

    if not isinstance(password, str) or not password:
        return jsonify({
            "error": "Необходимо указать пароль"
        }), 400

    email = email.strip().lower()

    if len(password) < 6:
        return jsonify({
            "error": "Пароль должен содержать минимум 6 символов"
        }), 400

    existing_user = User.query.filter_by(
        email=email
    ).first()

    if existing_user is not None:
        return jsonify({
            "error": "Пользователь с такой почтой уже существует"
        }), 409

    user = User(email=email)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    return jsonify({
        "message": "Пользователь зарегистрирован",
        "user": user.to_dict()
    }), 201


@auth_bp.post("/login")
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "Тело запроса должно содержать JSON"
        }), 400

    email = data.get("email")
    password = data.get("password")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({
            "error": "Необходимо указать почту и пароль"
        }), 400

    email = email.strip().lower()

    user = User.query.filter_by(
        email=email
    ).first()

    if user is None or not user.check_password(password):
        return jsonify({
            "error": "Неверная почта или пароль"
        }), 401

    access_token = create_access_token(
        identity=str(user.id)
    )

    return jsonify({
        "message": "Авторизация выполнена",
        "access_token": access_token,
        "user": user.to_dict()
    })