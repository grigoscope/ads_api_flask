from flask import Blueprint, jsonify, request
from flask_jwt_extended import get_jwt_identity, jwt_required

from app.extensions import db
from app.models import Advertisement, User


ads_bp = Blueprint(
    "ads",
    __name__,
    url_prefix="/ads"
)


def validate_advertisement_data(data, partial=False):
    if not isinstance(data, dict):
        return "Тело запроса должно содержать JSON"

    fields = [
        "title",
        "description"
    ]

    if not partial:
        for field in fields:
            if field not in data:
                return f"Не указано поле: {field}"

    for field in fields:
        if field in data:
            if not isinstance(data[field], str):
                return f"Поле {field} должно быть строкой"

            if not data[field].strip():
                return f"Поле {field} не должно быть пустым"

    return None


@ads_bp.get("")
def get_all_advertisements():
    advertisements = Advertisement.query.order_by(
        Advertisement.created_at.desc()
    ).all()

    return jsonify([
        advertisement.to_dict()
        for advertisement in advertisements
    ])


@ads_bp.get("/<int:advertisement_id>")
def get_advertisement(advertisement_id):
    advertisement = db.session.get(
        Advertisement,
        advertisement_id
    )

    if advertisement is None:
        return jsonify({
            "error": "Объявление не найдено"
        }), 404

    return jsonify(advertisement.to_dict())


@ads_bp.post("")
@jwt_required()
def create_advertisement():
    data = request.get_json(silent=True)

    error = validate_advertisement_data(data)

    if error:
        return jsonify({
            "error": error
        }), 400

    current_user_id = int(get_jwt_identity())

    user = db.session.get(
        User,
        current_user_id
    )

    if user is None:
        return jsonify({
            "error": "Пользователь не найден"
        }), 404

    advertisement = Advertisement(
        title=data["title"].strip(),
        description=data["description"].strip(),
        owner_id=current_user_id
    )

    db.session.add(advertisement)
    db.session.commit()

    return jsonify({
        "message": "Объявление создано",
        "advertisement": advertisement.to_dict()
    }), 201


@ads_bp.route(
    "/<int:advertisement_id>",
    methods=["PATCH", "PUT"]
)
@jwt_required()
def update_advertisement(advertisement_id):
    advertisement = db.session.get(
        Advertisement,
        advertisement_id
    )

    if advertisement is None:
        return jsonify({
            "error": "Объявление не найдено"
        }), 404

    current_user_id = int(get_jwt_identity())

    if advertisement.owner_id != current_user_id:
        return jsonify({
            "error": "Редактировать объявление может только владелец"
        }), 403

    data = request.get_json(silent=True)

    error = validate_advertisement_data(
        data,
        partial=True
    )

    if error:
        return jsonify({
            "error": error
        }), 400

    if not data:
        return jsonify({
            "error": "Не переданы данные для изменения"
        }), 400

    if "title" in data:
        advertisement.title = data["title"].strip()

    if "description" in data:
        advertisement.description = (
            data["description"].strip()
        )

    db.session.commit()

    return jsonify({
        "message": "Объявление изменено",
        "advertisement": advertisement.to_dict()
    })


@ads_bp.delete("/<int:advertisement_id>")
@jwt_required()
def delete_advertisement(advertisement_id):
    advertisement = db.session.get(
        Advertisement,
        advertisement_id
    )

    if advertisement is None:
        return jsonify({
            "error": "Объявление не найдено"
        }), 404

    current_user_id = int(get_jwt_identity())

    if advertisement.owner_id != current_user_id:
        return jsonify({
            "error": "Удалять объявление может только владелец"
        }), 403

    db.session.delete(advertisement)
    db.session.commit()

    return jsonify({
        "message": "Объявление удалено"
    })
