CREATE TABLE servidores (
    id                  SERIAL PRIMARY KEY,
    nome                VARCHAR(200) NOT NULL,
    nome_normalizado    VARCHAR(200) GENERATED ALWAYS AS (normalize_nome(nome)) STORED,
    cpf_mascarado       VARCHAR(14),
    matricula           VARCHAR(20),
    cargo_id            INTEGER NOT NULL REFERENCES cargos (id),
    orgao_id            INTEGER NOT NULL REFERENCES orgaos (id),
    classe              VARCHAR(10),
    uf                  CHAR(2),
    situacao            VARCHAR(20) NOT NULL,
    tipo_aposentadoria  VARCHAR(80),
    data_aposentadoria  DATE,
    CONSTRAINT servidores_uf_chk CHECK (uf ~ '^[A-Z]{2}$'),
    CONSTRAINT servidores_situacao_chk CHECK (situacao IN ('ATIVO', 'APOSENTADO')),
    CONSTRAINT servidores_aposentadoria_chk CHECK (
        situacao = 'APOSENTADO'
        OR (tipo_aposentadoria IS NULL AND data_aposentadoria IS NULL)
    )
);

COMMENT ON TABLE servidores IS 'Cadastro unificado de vínculos de servidores ativos e aposentados (uma pessoa pode ter mais de um vínculo).';
COMMENT ON COLUMN servidores.nome_normalizado IS 'Nome em maiúsculas sem acento, para busca exata e por similaridade.';
COMMENT ON COLUMN servidores.classe IS 'Classe do servidor no cargo (arquivo de aposentados).';
COMMENT ON COLUMN servidores.uf IS 'UF de exercício; NULL quando a fonte não informa (aposentados).';
