from app.db import describe_database_url

URL = "postgresql://dono:segredo123@ep-x.us-east-2.aws.neon.tech/neondb?sslmode=require"


def test_mascara_senha():
    texto = describe_database_url(URL)
    assert "segredo123" not in texto
    assert "password=***" in texto
    assert "host=ep-x.us-east-2.aws.neon.tech" in texto
    assert "sslmode=require" in texto
    assert "PROBLEMAS" not in texto


def test_aponta_aspas_e_espacos():
    texto = describe_database_url(f" '{URL}'\n")
    assert "aspas" in texto
    assert "espaços" in texto
    assert "segredo123" not in texto


def test_aponta_comando_psql():
    texto = describe_database_url(f"psql '{URL}'")
    assert "psql" in texto
    assert "segredo123" not in texto


def test_url_vazia():
    assert "vazia" in describe_database_url("")
