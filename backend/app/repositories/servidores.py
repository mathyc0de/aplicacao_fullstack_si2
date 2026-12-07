from app.db import db_cursor
from app.errors import InvalidCargoError, InvalidOrgaoError, NameNotFoundError
from app.normalizers import normalize_nome
from app.pagination import paginate
from app.serializers import serialize_servidor
from app.validators.query import SearchParams


# Os textos de cargo e órgão são comparados com normalize_nome() nos
# dois lados, para que os índices de trigrama em 06_indexes.sql sejam usados.
_CONTEM = "LIKE '%%' || normalize_nome(%s) || '%%'"


def _resolve_cargo(cursor, cargo: str) -> tuple[str, list]:
    cursor.execute(f"SELECT id FROM cargos WHERE normalize_nome(descricao) {_CONTEM}", (cargo,))
    cargo_ids = [row["id"] for row in cursor.fetchall()]
    if not cargo_ids:
        raise InvalidCargoError(
            f"Cargo não encontrado: {cargo}.",
            details={"cargo": cargo},
        )
    return "s.cargo_id = ANY(%s)", [cargo_ids]


def _resolve_orgao(cursor, orgao: str) -> tuple[str, list]:
    cursor.execute(
        f"SELECT id FROM orgaos WHERE normalize_nome(nome) {_CONTEM} "
        f"OR normalize_nome(sigla) {_CONTEM}",
        (orgao, orgao),
    )
    orgao_ids = [row["id"] for row in cursor.fetchall()]
    if not orgao_ids:
        raise InvalidOrgaoError(
            f"Instituição ou órgão não encontrado: {orgao}.",
            details={"orgao": orgao},
        )
    return "s.orgao_id = ANY(%s)", [orgao_ids]


def _filters(cursor, params: SearchParams) -> tuple[str, list]:
    clauses: list[str] = []
    values: list = []

    if params.nome:
        clauses.append("s.nome_normalizado = %s")
        values.append(normalize_nome(params.nome))
    if params.similar:
        clauses.append("s.nome_normalizado LIKE %s")
        values.append(normalize_nome(params.similar))
    if params.cargo:
        clause, extra = _resolve_cargo(cursor, params.cargo)
        clauses.append(clause)
        values.extend(extra)
    if params.orgao:
        clause, extra = _resolve_orgao(cursor, params.orgao)
        clauses.append(clause)
        values.extend(extra)
    if params.uf:
        clauses.append("s.uf = %s")
        values.append(params.uf)
    if params.situacao:
        clauses.append("s.situacao = %s")
        values.append(params.situacao)
    if params.salario is not None:
        clauses.append("s.remuneracao >= %s")
        values.append(params.salario)

    where = " WHERE " + " AND ".join(clauses) if clauses else ""
    return where, values


_ORDER_COLUMNS = {
    "nome": "s.nome",
    "remuneracao": "s.remuneracao",
    "cpf": "s.cpf_mascarado",
    "cargo": "s.cargo",
}
_has_remuneracao: bool | None = None


def _view_has_remuneracao(cursor) -> bool:
    global _has_remuneracao
    if _has_remuneracao is None:
        cursor.execute(
            """
            SELECT 1
            FROM information_schema.columns
            WHERE table_schema = 'public'
              AND table_name = 'vw_servidores'
              AND column_name = 'remuneracao'
            """
        )
        _has_remuneracao = cursor.fetchone() is not None
    return _has_remuneracao


def _order_sql(cursor, params: SearchParams) -> str:
    column = _ORDER_COLUMNS[params.ordenar]
    direction = "DESC" if params.ordem == "desc" else "ASC"
    if params.ordenar == "remuneracao":
        if not _view_has_remuneracao(cursor):
            return "s.nome ASC"
        return f"{column} {direction} NULLS LAST, s.nome ASC"
    if params.ordenar == "cpf":
        return f"regexp_replace(COALESCE(s.cpf_mascarado, ''), '\\D', '', 'g') {direction} NULLS LAST, s.nome ASC"
    return f"{column} {direction} NULLS LAST, s.nome ASC"


def search_servidores(params: SearchParams) -> dict:
    with db_cursor() as cursor:
        where, values = _filters(cursor, params)

        # Todos os filtros usam colunas de servidores, então a contagem
        # dispensa os JOINs da view.
        cursor.execute(f"SELECT COUNT(*) AS total FROM servidores s{where}", values)
        total = cursor.fetchone()["total"]

        if total == 0 and params.nome:
            raise NameNotFoundError(
                "Nenhum servidor encontrado com esse nome.",
                details={"nome": params.nome},
            )

        meta = paginate(total, params.page, params.limit)
        order_sql = _order_sql(cursor, params)
        cursor.execute(
            f"SELECT * FROM vw_servidores s{where} ORDER BY {order_sql} LIMIT %s OFFSET %s",
            [*values, params.limit, meta["offset"]],
        )
        items = [serialize_servidor(row) for row in cursor.fetchall()]

    return {
        "total": meta["total"],
        "page": meta["page"],
        "per_page": meta["per_page"],
        "last_page": meta["last_page"],
        "has_next": meta["has_next"],
        "has_prev": meta["has_prev"],
        "multiplo": meta["multiplo"],
        "items": items,
    }


def get_servidor(servidor_id: int) -> dict | None:
    with db_cursor() as cursor:
        cursor.execute("SELECT * FROM vw_servidores s WHERE s.id = %s", (servidor_id,))
        row = cursor.fetchone()
    return serialize_servidor(row) if row else None
