# Importa os arquivos do dados.gov.br colocados em db/data (montado em /data).
# Os nomes são procurados sem diferenciar maiúsculas: APOSENTADOS_MMAAAA.csv,
# aposentados_MMAAAA.csv, CARREIRA_MMAAAA.txt etc.

# Converte o MMAAAA do nome do arquivo em AAAA-MM-01 (vazio se não houver).
mes_referencia_do_arquivo() {
    local base
    base=$(basename "$1")
    if [[ $base =~ ([0-9]{2})([0-9]{4}) ]] \
        && (( 10#${BASH_REMATCH[1]} >= 1 && 10#${BASH_REMATCH[1]} <= 12 )); then
        echo "${BASH_REMATCH[2]}-${BASH_REMATCH[1]}-01"
    fi
}

importar_oficial() {
    local apos="" carr="" f

    shopt -s nocaseglob
    for f in /data/APOSENTADOS*.csv; do
        if [ -f "$f" ]; then apos="$f"; break; fi
    done
    for f in /data/CARREIRA*.txt /data/CARREIRA*.csv; do
        if [ -f "$f" ]; then carr="$f"; break; fi
    done
    shopt -u nocaseglob

    # Avisa sobre arquivos que não seguem os nomes esperados (ex.: erro de
    # digitação), para não importar só parte dos dados em silêncio.
    for f in /data/*; do
        [ -f "$f" ] || continue
        if [ "$f" != "$apos" ] && [ "$f" != "$carr" ]; then
            echo "import_oficial: AVISO: arquivo ignorado: $f" \
                "(esperado APOSENTADOS_MMAAAA.csv ou CARREIRA_MMAAAA.txt)"
        fi
    done

    if [ -z "$apos" ] && [ -z "$carr" ]; then
        echo "import_oficial: nenhum arquivo em db/data, mantendo os dados de exemplo"
        return 0
    fi

    echo "import_oficial: aposentados=${apos:-nenhum} carreiras=${carr:-nenhum}"

    local vars=()
    if [ -n "$apos" ]; then
        vars+=(-v "apos_file=$apos" -v "apos_ref=$(mes_referencia_do_arquivo "$apos")")
    fi
    if [ -n "$carr" ]; then
        vars+=(-v "carr_file=$carr" -v "carr_ref=$(mes_referencia_do_arquivo "$carr")")
    fi

    PGHOST= PGHOSTADDR= psql -v ON_ERROR_STOP=1 --no-psqlrc --no-password \
        --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
        --single-transaction "${vars[@]}" -f - <<'SQL'
SET maintenance_work_mem = '512MB';

CREATE FUNCTION pg_temp.limpa(t text) RETURNS text
LANGUAGE sql IMMUTABLE AS $$
    SELECT NULLIF(btrim(regexp_replace(coalesce(t, ''), '\s+', ' ', 'g')), '')
$$;

CREATE FUNCTION pg_temp.data_br(t text) RETURNS date
LANGUAGE plpgsql AS $$
BEGIN
    IF t !~ '^[0-9]{8}$' THEN
        RETURN NULL;
    END IF;
    RETURN to_date(t, 'DDMMYYYY');
EXCEPTION WHEN others THEN
    RETURN NULL;
END
$$;

-- Valores no formato brasileiro: "9.996,79", "0,00".
CREATE FUNCTION pg_temp.valor_br(t text) RETURNS numeric
LANGUAGE sql IMMUTABLE AS $$
    SELECT CASE WHEN t ~ '^[0-9]{1,3}(\.[0-9]{3})*,[0-9]{2}$'
                THEN replace(replace(t, '.', ''), ',', '.')::numeric END
$$;

-- Os arquivos trazem linhas de subtotal ("TOTAL DA CARREIRA 001:",
-- "TOTAL GERAL:") e, às vezes, a linha de cabeçalho: nenhuma é servidor.
CREATE FUNCTION pg_temp.linha_valida(nome text) RETURNS boolean
LANGUAGE sql IMMUTABLE AS $$
    SELECT length(nome) >= 2
       AND lower(nome) <> 'nome'
       AND nome !~* '^TOTAL( DA CARREIRA [0-9]+| GERAL)\s*:?$'
$$;

DROP INDEX IF EXISTS idx_servidores_nome_norm, idx_servidores_nome_trgm,
    idx_servidores_cargo, idx_servidores_orgao, idx_servidores_filtros,
    idx_orgaos_nome_trgm, idx_orgaos_sigla_trgm, idx_cargos_descricao_trgm;

TRUNCATE servidores, cargos, orgaos RESTART IDENTITY;

\if :{?apos_file}
-- Sem HEADER: o arquivo de aposentados costuma vir sem cabeçalho, e o
-- cabeçalho, quando existe, é descartado por linha_valida().
CREATE TEMP TABLE raw_apos (linha text) ON COMMIT DROP;
COPY raw_apos FROM :'apos_file'
    WITH (FORMAT csv, DELIMITER E'\x02', QUOTE E'\x01', ENCODING 'LATIN1');

CREATE TEMP TABLE apos ON COMMIT DROP AS
SELECT left(pg_temp.limpa(f[1]), 200)                               AS nome,
       left(pg_temp.limpa(f[2]), 14)                                AS cpf,
       left(pg_temp.limpa(f[3]), 20)                                AS matricula,
       left(coalesce(pg_temp.limpa(f[4]), 'NAO INFORMADO'), 200)    AS orgao,
       left(pg_temp.limpa(f[5]), 30)                                AS sigla,
       left(coalesce(pg_temp.limpa(f[7]), 'NAO INFORMADO'), 200)    AS cargo,
       left(pg_temp.limpa(f[8]), 10)                                AS classe,
       left(pg_temp.limpa(f[9]), 10)                                AS padrao,
       left(NULLIF(pg_temp.limpa(f[11]), '000'), 10)                AS nivel,
       left(pg_temp.limpa(f[12]), 80)                               AS tipo,
       left(pg_temp.limpa(f[13]), 200)                              AS fund_legal,
       left(NULLIF(btrim(pg_temp.limpa(f[14]), ' ,'), ''), 200)     AS portaria,
       pg_temp.data_br(pg_temp.limpa(f[15]))                        AS dt,
       left(pg_temp.limpa(f[17], 200))                              AS nome_ocorrencia,
       pg_temp.data_br(pg_temp.limpa(f[17]))                        AS data_ingresso,
       pg_temp.valor_br(pg_temp.limpa(f[18]))                       AS valor
FROM (SELECT string_to_array(linha, ';') AS f FROM raw_apos) x
WHERE pg_temp.linha_valida(pg_temp.limpa(f[1]));

INSERT INTO cargos (descricao)
SELECT DISTINCT ON (upper(cargo)) cargo FROM apos ORDER BY upper(cargo)
ON CONFLICT (upper(descricao)) DO NOTHING;

-- O arquivo de aposentados não informa UF: uf_sede fica NULL aqui e é
-- preenchida depois a partir dos ativos, se houver arquivo de carreiras.
INSERT INTO orgaos (nome, sigla)
SELECT DISTINCT ON (upper(a.orgao)) a.orgao, a.sigla
FROM apos a
WHERE NOT EXISTS (SELECT 1 FROM orgaos o WHERE upper(o.nome) = upper(a.orgao))
ORDER BY upper(a.orgao);

INSERT INTO servidores (
    nome, cpf_mascarado, matricula, cargo_id, orgao_id, classe, padrao, nivel,
    situacao, remuneracao, mes_referencia, tipo_aposentadoria,
    data_aposentadoria, fundamento_legal, portaria, data_ingresso, nome_ocorrencia
)
SELECT a.nome, a.cpf, a.matricula, c.id, o.id, a.classe, a.padrao, a.nivel,
       'APOSENTADO', a.valor, NULLIF(:'apos_ref', '')::date, a.tipo,
       a.dt, a.fund_legal, a.portaria, a.data_ingresso, a.nome_ocorrencia
FROM apos a
JOIN cargos c ON upper(c.descricao) = upper(a.cargo)
JOIN orgaos o ON upper(o.nome) = upper(a.orgao);
\endif

\if :{?carr_file}
CREATE TEMP TABLE raw_carr (linha text) ON COMMIT DROP;
COPY raw_carr FROM :'carr_file'
    WITH (FORMAT csv, DELIMITER E'\x02', QUOTE E'\x01', ENCODING 'LATIN1');

CREATE TEMP TABLE carr ON COMMIT DROP AS
SELECT left(pg_temp.limpa(f[1]), 200)                               AS nome,
       left(pg_temp.limpa(f[2]), 14)                                AS cpf,
       left(coalesce(pg_temp.limpa(f[4]), 'NAO INFORMADO'), 200)    AS cargo,
       CASE WHEN upper(pg_temp.limpa(f[5])) ~ '^[A-Z]{2}$'
            THEN upper(pg_temp.limpa(f[5])) END                     AS uf,
       left(coalesce(pg_temp.limpa(f[6]), 'NAO INFORMADO'), 200)    AS orgao,
       pg_temp.valor_br(pg_temp.limpa(f[8]))                        AS valor
FROM (SELECT string_to_array(linha, ';') AS f FROM raw_carr) x
WHERE pg_temp.linha_valida(pg_temp.limpa(f[1]));

INSERT INTO cargos (descricao)
SELECT DISTINCT ON (upper(cargo)) cargo FROM carr ORDER BY upper(cargo)
ON CONFLICT (upper(descricao)) DO NOTHING;

INSERT INTO orgaos (nome, uf_sede)
SELECT min(c.orgao), mode() WITHIN GROUP (ORDER BY c.uf)
FROM carr c
WHERE NOT EXISTS (SELECT 1 FROM orgaos o WHERE upper(o.nome) = upper(c.orgao))
GROUP BY upper(c.orgao);

UPDATE orgaos o
SET uf_sede = x.uf
FROM (SELECT upper(orgao) AS k, mode() WITHIN GROUP (ORDER BY uf) AS uf
      FROM carr GROUP BY 1) x
WHERE o.uf_sede IS NULL AND x.uf IS NOT NULL AND upper(o.nome) = x.k;

INSERT INTO servidores (
    nome, cpf_mascarado, cargo_id, orgao_id, uf, situacao, remuneracao, mes_referencia
)
SELECT c2.nome, c2.cpf, c.id, o.id, coalesce(c2.uf, o.uf_sede), 'ATIVO',
       c2.valor, NULLIF(:'carr_ref', '')::date
FROM carr c2
JOIN cargos c ON upper(c.descricao) = upper(c2.cargo)
JOIN orgaos o ON upper(o.nome) = upper(c2.orgao);
\endif

\i /docker-entrypoint-initdb.d/06_indexes.sql
ANALYZE servidores;
ANALYZE cargos;
ANALYZE orgaos;
SQL
}

importar_oficial || echo "import_oficial: falhou, mantendo os dados de exemplo"
