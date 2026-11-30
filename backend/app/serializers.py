def serialize_servidor(row: dict) -> dict:
    return {
        "id": row["id"],
        "nome": row["nome"],
        "cpf_mascarado": row["cpf_mascarado"],
        "matricula": row["matricula"],
        "uf": row["uf"],
        "situacao": row["situacao"],
        "tipo_aposentadoria": row["tipo_aposentadoria"],
        "data_aposentadoria": row["data_aposentadoria"].isoformat()
        if row["data_aposentadoria"]
        else None,
        "classe": row["classe"],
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
