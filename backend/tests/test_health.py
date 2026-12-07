def test_raiz_lista_rotas(client):
    response = client.get("/")
    assert response.status_code == 200
    payload = response.get_json()
    assert payload["service"] == "servidores-api"
    assert "/health" in payload["rotas"]
    assert "/api/servidores" in payload["rotas"]


def test_rota_inexistente(client):
    response = client.get("/api/nao-existe")
    assert response.status_code == 404
    payload = response.get_json()
    assert payload["error"] == "pagina_inexistente"
