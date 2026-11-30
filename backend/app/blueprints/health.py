import logging

from flask import Blueprint, jsonify

from app.db import db_cursor
from app.health_payload import build_health_payload

health_bp = Blueprint("health", __name__)
logger = logging.getLogger(__name__)


@health_bp.get("/health")
def health():
    try:
        with db_cursor() as cursor:
            cursor.execute("SELECT 1 AS ok")
            cursor.fetchone()
        payload = build_health_payload(True)
    except Exception as exc:
        # Mensagem do psycopg (host, autenticação, SSL...); não contém a senha.
        logger.error("health: falha ao conectar no banco: %s: %s", type(exc).__name__, exc)
        payload = build_health_payload(False)
    return jsonify(payload)
