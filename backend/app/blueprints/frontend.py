"""Serve o frontend estático pelo próprio Flask (deploy de serviço único).

Só é registrado quando FRONTEND_DIR aponta para uma pasta existente. No
docker-compose local quem serve o front continua sendo o nginx.
"""
from pathlib import Path

from flask import Blueprint, abort, send_from_directory


def create_frontend_blueprint(frontend_dir: str) -> Blueprint:
    root = Path(frontend_dir).resolve()
    bp = Blueprint("frontend", __name__)

    @bp.get("/")
    def index():
        return send_from_directory(root, "index.html")

    @bp.get("/<path:filename>")
    def asset(filename: str):
        # /api/... e /health têm rotas próprias e são resolvidas antes desta.
        if filename.startswith("api/"):
            abort(404)
        if (root / filename).is_file():
            return send_from_directory(root, filename)
        abort(404)

    return bp
