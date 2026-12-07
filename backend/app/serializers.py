def _iso(value):
    return value.isoformat() if value else None


def _decimal(value):
    return float(value) if value is not None else None


def serialize_servidor(row: dict) -> dict:
    return {
        "id": row["id"],
        "nome": row["nome"],
        "cpf_mascarado": row.get("cpf_mascarado"),
        "matricula": row.get("matricula"),
        "uf": row.get("uf"),
        "situacao": row["situacao"],
        "nome_ocorrencia": row.get("nome_ocorrencia"),
        "classe": row.get("classe") or row.get("cargo_classe"),
        "padrao": row.get("padrao"),
        "nivel": row.get("nivel"),
        "remuneracao": _decimal(row.get("remuneracao")),
        "mes_referencia": _iso(row.get("mes_referencia")),
        "tipo_aposentadoria": row.get("tipo_aposentadoria"),
        "data_aposentadoria": _iso(row.get("data_aposentadoria")),
        "data_ingresso": _iso(row.get("data_ingresso")),
        "fundamento_legal": row.get("fundamento_legal"),
        "portaria": row.get("portaria"),
        "cargo": {
            "id": row["cargo_id"],
            "descricao": row["cargo"],
        },
        "orgao": {
            "id": row["orgao_id"],
            "nome": row["orgao"],
            "sigla": row.get("orgao_sigla"),
            "uf_sede": row.get("uf_sede"),
        },
    }


def serialize_cargo(row: dict) -> dict:
    return {
        "id": row["id"],
        "descricao": row["descricao"],
    }


def serialize_orgao(row: dict) -> dict:
    return {
        "id": row["id"],
        "nome": row["nome"],
        "sigla": row["sigla"],
        "uf_sede": row["uf_sede"],
    }
