from flask import Blueprint, jsonify

bp = Blueprint("moj", __name__)


@bp.get("/")
def hello_world():
    return jsonify({"message": "Hello World!"})
