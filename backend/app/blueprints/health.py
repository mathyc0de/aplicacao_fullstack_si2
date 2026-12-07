from flask import Blueprint, jsonify

from app.db import database_ok
from app.health_payload import build_health_payload

health_bp = Blueprint("health", __name__)


@health_bp.get("/health")
def health():
    return jsonify(build_health_payload(database_ok()))
