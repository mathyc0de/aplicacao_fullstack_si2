#!/usr/bin/env bash
# Cria as tabelas, índices, view e dados de exemplo num PostgreSQL remoto
# (Neon) executando os arquivos db/init/*.sql em ordem, numa única transação.
#
# Uso:
#   export DATABASE_URL='postgresql://...'   # connection string do Neon
#   ./db/neon_init.sh            # primeira vez
#   ./db/neon_init.sh --reset    # apaga os objetos do projeto e recria
#
# A credencial vem só da variável de ambiente: nada é gravado no repositório.
set -euo pipefail

if [ -z "${DATABASE_URL:-}" ]; then
    echo "neon_init: defina DATABASE_URL com a connection string do Neon" >&2
    exit 2
fi

dir="$(cd "$(dirname "$0")/init" && pwd)"
args=(-v ON_ERROR_STOP=1 --no-psqlrc --single-transaction)

reset_sql=""
if [ "${1:-}" = "--reset" ]; then
    reset_sql="DROP VIEW IF EXISTS vw_servidores;
DROP TABLE IF EXISTS servidores, cargos, orgaos CASCADE;
DROP FUNCTION IF EXISTS normalize_nome(text);"
fi

# 13_import_oficial.sh não entra: ele lê arquivos do disco do servidor, o que
# não é possível no Neon. Para os dados oficiais use db/import/load_csv.py.

{
    [ -n "$reset_sql" ] && echo "$reset_sql"
    for f in "$dir"/*.sql; do
        echo "\\echo neon_init: $(basename "$f")"
        echo "\\i '$f'"
    done
} | psql "${args[@]}" "$DATABASE_URL" -f -

psql --no-psqlrc -At "$DATABASE_URL" -c \
    "SELECT 'neon_init: ' || count(*) || ' servidores, ' ||
            (SELECT count(*) FROM cargos) || ' cargos, ' ||
            (SELECT count(*) FROM orgaos) || ' órgãos' FROM servidores"
