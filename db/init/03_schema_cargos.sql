CREATE TABLE cargos (
    id          SERIAL PRIMARY KEY,
    descricao   VARCHAR(200) NOT NULL
);

CREATE UNIQUE INDEX cargos_descricao_uniq ON cargos (upper(descricao));

COMMENT ON TABLE cargos IS 'Cargos do Executivo Federal (dados.gov.br).';
