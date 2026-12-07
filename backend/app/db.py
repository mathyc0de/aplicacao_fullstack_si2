import os
import threading
from contextlib import contextmanager

import psycopg
from flask import current_app, Flask
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool

from app.errors import QueryTimeoutError

_pool: ConnectionPool | None = None
_pool_lock = threading.Lock()


def _build_pool(database_url: str, connect_timeout: int, statement_timeout_ms: int) -> ConnectionPool:
    def configure(conn: psycopg.Connection) -> None:
        conn.execute(f"SET statement_timeout = {int(statement_timeout_ms)}")
        conn.commit()

    return ConnectionPool(
        database_url,
        min_size=0,
        max_size=int(os.getenv("DB_POOL_MAX", "4")),
        timeout=connect_timeout,
        kwargs={
            "row_factory": dict_row,
            "connect_timeout": connect_timeout,
        },
        configure=configure,
        open=True,
        num_workers=1,
    )


def get_pool() -> ConnectionPool:
    global _pool
    if _pool is not None:
        return _pool
    with _pool_lock:
        if _pool is None:
            _pool = _build_pool(
                current_app.config["DATABASE_URL"],
                int(current_app.config["DB_CONNECT_TIMEOUT"]),
                int(current_app.config["QUERY_TIMEOUT_MS"]),
            )
    return _pool


def warm_pool(app: Flask) -> None:
    """Abre uma conexão em segundo plano para o Neon acordar antes da busca."""
    if app.config.get("TESTING"):
        return

    def _open() -> None:
        with app.app_context():
            try:
                with get_pool().connection(timeout=app.config["DB_CONNECT_TIMEOUT"]) as conn:
                    conn.execute("SELECT 1")
                    conn.commit()
            except Exception:
                return

    threading.Thread(target=_open, name="db-warm", daemon=True).start()


def database_ok(wait_seconds: float = 2) -> bool:
    try:
        with get_pool().connection(timeout=wait_seconds) as conn:
            conn.execute("SELECT 1")
            conn.commit()
        return True
    except Exception:
        return False


def close_pool() -> None:
    global _pool
    with _pool_lock:
        pool, _pool = _pool, None
    if pool is not None:
        pool.close()


@contextmanager
def db_cursor():
    with get_pool().connection() as conn:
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
