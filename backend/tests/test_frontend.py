from pathlib import Path

import pytest

from app import create_app
from tests.conftest import TestConfig

FRONTEND = Path(__file__).resolve().parents[2] / "frontend"


@pytest.fixture
def front_client():
    class FrontConfig(TestConfig):
        FRONTEND_DIR = str(FRONTEND)
        RATE_LIMIT = "5 per minute"

    return create_app(FrontConfig).test_client()


def test_serve_index(front_client):
    response = front_client.get("/")
    assert response.status_code == 200
    assert b"<!DOCTYPE html>" in response.data


def test_serve_assets(front_client):
    assert front_client.get("/js/backend.js").status_code == 200
    assert front_client.get("/css/tokens.css").status_code == 200


def test_assets_nao_consomem_limite(front_client):
    for _ in range(20):
        assert front_client.get("/js/main.js").status_code == 200


def test_arquivo_inexistente_e_api_continuam_404_json(front_client):
    for path in ("/nao-existe.js", "/api/nao-existe", "/../backend/wsgi.py"):
        response = front_client.get(path)
        assert response.status_code == 404
        assert response.get_json()["error"] == "pagina_inexistente"


def test_sem_frontend_dir_raiz_e_404(client):
    assert client.get("/").status_code == 404
