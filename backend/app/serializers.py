def _iso(value):
    return value.isoformat() if value else None


def _decimal(value):
    return float(value) if value is not None else None


def serialize_servidor(row: dict) -> dict:
    return {
        "id": row["id"],
        "nome": row["nome"],
        "cpf_mascarado": row["cpf_mascarado"],
        "matricula": row["matricula"],
        "uf": row["uf"],
        "situacao": row["situacao"],
        "classe": row["classe"],
        "padrao": row["padrao"],
        "nivel": row["nivel"],
        "remuneracao": _decimal(row["remuneracao"]),
        "mes_referencia": _iso(row["mes_referencia"]),
        "tipo_aposentadoria": row["tipo_aposentadoria"],
        "data_aposentadoria": _iso(row["data_aposentadoria"]),
        "data_ingresso": _iso(row["data_ingresso"]),
        "fundamento_legal": row["fundamento_legal"],
        "portaria": row["portaria"],
        "cargo": {
            "id": row["cargo_id"],
            "descricao": row["cargo"],
        },
        "orgao": {
            "id": row["orgao_id"],
            "nome": row["orgao"],
            "sigla": row["orgao_sigla"],
            "uf_sede": row["uf_sede"],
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
