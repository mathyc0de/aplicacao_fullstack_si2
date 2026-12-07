from flask import Blueprint, jsonify

from app.db import database_ok
from app.health_payload import build_health_payload

health_bp = Blueprint("health", __name__)

_ROTAS = (
    "/health",
    "/api/servidores",
    "/api/servidores/<id>",
    "/api/cargos",
    "/api/orgaos",
    "/api/ufs",
    "/api/estatisticas",
)


@health_bp.get("/")
def index():
    return jsonify(
        {
            "service": "servidores-api",
            "message": "API de consulta a servidores do Executivo Federal.",
            "rotas": list(_ROTAS),
        }
    )


@health_bp.get("/health")
def health():
    return jsonify(build_health_payload(database_ok()))
