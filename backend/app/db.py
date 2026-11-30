import logging
from contextlib import contextmanager

import psycopg
from psycopg.conninfo import conninfo_to_dict
from flask import current_app, g
from psycopg.rows import dict_row

from app.errors import QueryTimeoutError

logger = logging.getLogger(__name__)


def describe_database_url(url: str | None) -> str:
    """Resumo da DATABASE_URL para log, sem a senha.

    Aponta problemas comuns ao colar a string no painel do Render: aspas,
    espaços, quebra de linha ou o comando psql junto.
    """
    if not url:
        return "DATABASE_URL vazia ou não definida"
    problemas = []
    if url != url.strip():
        problemas.append("espaços ou quebra de linha no início/fim")
    texto = url.strip()
    if texto[:1] in ("'", '"') or texto[-1:] in ("'", '"'):
        problemas.append("aspas em volta do valor")
    if texto.lower().startswith("psql"):
        problemas.append("começa com 'psql' (cole só a URL postgresql://...)")
    try:
        partes = conninfo_to_dict(texto.strip("'\""))
    except Exception:
        # Não repete a mensagem do erro: ela pode trazer o texto com a senha.
        problemas.append("formato inválido (esperado postgresql://USUARIO:SENHA@HOST/BANCO?sslmode=require)")
        partes = {}
    resumo = ", ".join(
        f"{chave}={'***' if chave == 'password' else valor}"
        for chave, valor in sorted(partes.items())
    )
    texto_final = f"DATABASE_URL -> {resumo or '(não interpretada)'}"
    if problemas:
        texto_final += " | PROBLEMAS: " + "; ".join(problemas)
    return texto_final


def get_connection() -> psycopg.Connection:
    if "db_conn" not in g:
        g.db_conn = psycopg.connect(
            current_app.config["DATABASE_URL"],
            connect_timeout=current_app.config["DB_CONNECT_TIMEOUT"],
            row_factory=dict_row,
            options=f"-c statement_timeout={current_app.config['QUERY_TIMEOUT_MS']}",
        )
    return g.db_conn


def close_connection(_error=None) -> None:
    conn = g.pop("db_conn", None)
    if conn is not None:
        conn.close()


@contextmanager
def db_cursor():
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            yield cursor
        conn.commit()
    except psycopg.errors.QueryCanceled as exc:
        conn.rollback()
        raise QueryTimeoutError(
            "A busca excedeu o tempo máximo permitido."
        ) from exc
    except Exception:
        conn.rollback()
        raise
