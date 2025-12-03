from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash
from models import User
from jwt_utils import create_jwt

api_bp = Blueprint("api", __name__)

@api_bp.route("/token", methods=["POST"])
def api_token():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    user = User.get(username)
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid credentials"}), 401

    token = create_jwt(user.id, user.role)
    return jsonify({"access_token": token})
