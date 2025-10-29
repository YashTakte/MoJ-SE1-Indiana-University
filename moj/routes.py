from __future__ import annotations
from flask import Blueprint, jsonify
bp = Blueprint("routes", __name__)
@bp.get("/")
@bp.get("/index")
def index():
    """Main 'Hello World' route (proof-of-life)."""
    return jsonify({"message": "Hello World!"}), 200
