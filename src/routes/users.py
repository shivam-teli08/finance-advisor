from flask import Blueprint, jsonify,g
from src.middlewares.auth_middleware import jwt_required
from src.controllers.usercontroller import UserController

users_bp = Blueprint("users", __name__)
u = UserController()


@users_bp.route("/signup", methods=["POST"])
def signup():
    return u.signup()


@users_bp.route("/login", methods=["POST"])
def login():
    return u.login()

@users_bp.route("/profile", methods=["GET"])
@jwt_required
def profile():
    return jsonify({
        "message": "protected route success",
        "user_id": g.user_id,
        "email": g.user_email
    }), 200