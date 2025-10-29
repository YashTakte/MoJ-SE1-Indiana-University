"""HTTP routes for the Ministry of Jokes app."""
from __future__ import annotations
from flask import Blueprint, jsonify
bp = Blueprint("routes", __name__)
@bp.get("/")
def hello_world():
    """Proof-of-life route."""
    return jsonify({"message": "Hello World!"}), 200
