from flask import Blueprint, jsonify

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/login", methods=["GET"])
def login():
    return jsonify({"message": "Hello from auth login!"})

@auth_bp.route("/logout", methods=["GET"])
def logout():
    return jsonify({"message": "Hello from auth logout!"})
