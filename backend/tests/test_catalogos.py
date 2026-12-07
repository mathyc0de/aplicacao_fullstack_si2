from app.constants import UFS_VALIDAS
from app.repositories.catalogos import list_ufs


def test_lista_de_ufs_nao_consulta_o_banco():
    rows = list_ufs()
    assert [row["uf"] for row in rows] == sorted(UFS_VALIDAS)
    assert all(row["total"] is None for row in rows)
