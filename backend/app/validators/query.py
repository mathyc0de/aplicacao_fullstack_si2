from dataclasses import dataclass

from flask import current_app

from app.constants import SITUACOES_VALIDAS
from app.errors import InvalidParameterError, InvalidStringError
from app.normalizers import compact_spaces
from app.security.sql_guard import reject_sql_payload
from app.validators.nome import validate_nome_exato, validate_similar
from app.validators.uf import validate_uf


SORT_FIELDS = {"nome", "remuneracao", "cpf", "cargo"}
SORT_DIRS = {"asc", "desc"}


@dataclass(frozen=True)
class SearchParams:
    nome: str | None
    similar: str | None
    cargo: str | None
    uf: str | None
    orgao: str | None
    situacao: str | None
    salario: float | None
    page: int
    limit: int
    ordenar: str
    ordem: str


def _optional_text(raw: str | None, field: str, *, min_len: int = 2) -> str | None:
    if raw is None or raw == "":
        return None
    reject_sql_payload(raw, field)
    value = compact_spaces(raw)
    if len(value) < min_len:
        raise InvalidStringError(f"O parâmetro {field} deve ter pelo menos {min_len} caracteres.")
    return value

def _optional_salary(raw: str | None) -> float | None:
    if raw is None or str(raw).strip() == "":
        return None
    cleaned = str(raw).strip().replace("R$", "").replace("r$", "").strip()
    reject_sql_payload(cleaned, "salario")
    # Aceita formato BR (5.000,00) ou ponto decimal (5000.00)
    if "," in cleaned:
        cleaned = cleaned.replace(".", "").replace(",", ".")
    try:
        value = float(cleaned)
    except ValueError as exc:
        raise InvalidParameterError("O parâmetro salario deve ser um número válido.") from exc
    if value < 0:
        raise InvalidParameterError("O parâmetro salario não pode ser negativo.")
    return value

def _positive_int(raw: str | None, field: str, default: int, maximum: int | None = None) -> int:
    if raw is None or raw == "":
        return default
    reject_sql_payload(raw, field)
    if not str(raw).isdigit():
        raise InvalidParameterError(f"O parâmetro {field} deve ser um número inteiro positivo.")
    value = int(raw)
    if value < 1:
        raise InvalidParameterError(f"O parâmetro {field} deve ser maior ou igual a 1.")
    if maximum is not None and value > maximum:
        raise InvalidParameterError(f"O parâmetro {field} não pode ser maior que {maximum}.")
    return value


def parse_search_params(args) -> SearchParams:
    allowed = {
        "nome",
        "similar",
        "cargo",
        "uf",
        "orgao",
        "situacao",
        "salario",
        "remuneracao",
        "page",
        "limit",
        "per_page",
        "ordenar",
        "ordem",
    }
    unknown = sorted(set(args.keys()) - allowed)
    if unknown:
        raise InvalidParameterError(
            "Parâmetros de busca inválidos.",
            details={"desconhecidos": unknown, "permitidos": sorted(allowed)},
        )

    nome_raw = args.get("nome")
    similar_raw = args.get("similar")
    if nome_raw:
        reject_sql_payload(nome_raw, "nome")
        nome = validate_nome_exato(nome_raw)
    else:
        nome = None
    if similar_raw:
        reject_sql_payload(similar_raw, "similar")
        similar = validate_similar(similar_raw)
    else:
        similar = None
    if nome and similar:
        raise InvalidParameterError("Use apenas um de nome ou similar na mesma consulta.")

    cargo = _optional_text(args.get("cargo"), "cargo")
    orgao = _optional_text(args.get("orgao"), "orgao")
    uf_raw = args.get("uf")
    uf = validate_uf(uf_raw) if uf_raw else None

    situacao_raw = args.get("situacao")
    situacao = None
    if situacao_raw:
        reject_sql_payload(situacao_raw, "situacao")
        situacao = situacao_raw.strip().upper()
        if situacao not in SITUACOES_VALIDAS:
            raise InvalidParameterError(
                "Situação inválida. Use ATIVO ou APOSENTADO.",
                details={"situacao": situacao_raw},
            )

    salario = _optional_salary(args.get("salario") if args.get("salario") is not None else args.get("remuneracao"))

    max_page = current_app.config["MAX_PAGE_SIZE"]
    default_page = current_app.config["DEFAULT_PAGE_SIZE"]
    limit_raw = args.get("limit", args.get("per_page"))
    limit = _positive_int(limit_raw, "limit", default_page, max_page)
    page = _positive_int(args.get("page"), "page", 1)

    if not any([nome, similar, cargo, uf, orgao, situacao, salario is not None]):
        raise InvalidParameterError("Informe ao menos um filtro de busca.")

    ordenar_raw = args.get("ordenar")
    if ordenar_raw:
        reject_sql_payload(ordenar_raw, "ordenar")
        ordenar = ordenar_raw.strip().lower()
        if ordenar not in SORT_FIELDS:
            raise InvalidParameterError(
                "Ordenação inválida. Use nome ou remuneracao.",
                details={"ordenar": ordenar_raw},
            )
    else:
        ordenar = "nome"

    ordem_raw = args.get("ordem")
    if ordem_raw:
        reject_sql_payload(ordem_raw, "ordem")
        ordem = ordem_raw.strip().lower()
        if ordem not in SORT_DIRS:
            raise InvalidParameterError(
                "Direção inválida. Use asc ou desc.",
                details={"ordem": ordem_raw},
            )
    else:
        ordem = "desc" if ordenar == "remuneracao" else "asc"

    return SearchParams(
        nome=nome,
        similar=similar,
        cargo=cargo,
        uf=uf,
        orgao=orgao,
        situacao=situacao,
        salario=salario,
        page=page,
        limit=limit,
        ordenar=ordenar,
        ordem=ordem,
    )
