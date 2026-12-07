from threading import Lock

from app.constants import UFS_VALIDAS
from app.db import db_cursor
from app.serializers import serialize_cargo, serialize_orgao

_cache: dict[str, list] = {}
_cache_lock = Lock()


def _cached(key: str, loader) -> list:
    with _cache_lock:
        cached = _cache.get(key)
    if cached is not None:
        return cached
    loaded = loader()
    with _cache_lock:
        _cache[key] = loaded
    return loaded


def list_cargos() -> list[dict]:
    def load() -> list[dict]:
        with db_cursor() as cursor:
            cursor.execute("SELECT id, descricao FROM cargos ORDER BY descricao")
            return [serialize_cargo(row) for row in cursor.fetchall()]

    return _cached("cargos", load)


def list_orgaos() -> list[dict]:
    def load() -> list[dict]:
        with db_cursor() as cursor:
            cursor.execute("SELECT id, nome, sigla, uf_sede FROM orgaos ORDER BY nome")
            return [serialize_orgao(row) for row in cursor.fetchall()]

    return _cached("orgaos", load)


def list_ufs() -> list[dict]:
    # A lista de estados é fixa. Contar servidores aqui varreria a tabela inteira
    # a cada abertura da tela.
    return [{"uf": uf, "total": None} for uf in sorted(UFS_VALIDAS)]
