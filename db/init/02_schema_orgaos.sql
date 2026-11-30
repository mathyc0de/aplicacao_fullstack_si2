CREATE TABLE orgaos (
    id             SERIAL PRIMARY KEY,
    nome           VARCHAR(200) NOT NULL,
    sigla          VARCHAR(30),
    uf_sede        CHAR(2),
    CONSTRAINT orgaos_uf_sede_chk CHECK (uf_sede ~ '^[A-Z]{2}$')
);

COMMENT ON TABLE orgaos IS 'Órgãos e instituições do Poder Executivo Federal.';
COMMENT ON COLUMN orgaos.uf_sede IS 'UF mais frequente entre os ativos do órgão; usada quando o ativo não tem UF de exercício. NULL quando desconhecida.';
