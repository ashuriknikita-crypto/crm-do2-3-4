from flask import Blueprint, g, jsonify, request, session

from backend.api import api_bp
from backend.auth import login_required, role_required
from backend.extensions import db
from backend.models import User

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not username or not email or not password:
        return jsonify({"error": "username, email и password обязательны"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "username уже занят"}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "email уже занят"}), 409

    allowed_roles = {"admin", "manager", "worker"}
    role = data.get("role", "worker")
    if role not in allowed_roles:
        return jsonify({"error": "недопустимая роль"}), 400

    user = User(username=username, email=email, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    session["user_id"] = user.id
    return jsonify({"id": user.id, "username": user.username, "role": user.role}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")

    user = User.query.filter_by(username=username).first()
    if user is None or not user.check_password(password):
        return jsonify({"error": "Неверный username или пароль"}), 401

    session["user_id"] = user.id
    return jsonify({"id": user.id, "username": user.username, "role": user.role})


@auth_bp.route("/me", methods=["GET"])
@login_required
def me():
    return jsonify({"id": g.user.id, "username": g.user.username, "role": g.user.role})


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.pop("user_id", None)
    return jsonify({"status": "ok"})


api_bp.register_blueprint(auth_bp, url_prefix="/auth")
