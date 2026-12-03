CREATE TABLE servidores (
    id                  SERIAL PRIMARY KEY,
    nome                VARCHAR(200) NOT NULL,
    nome_normalizado    VARCHAR(200) GENERATED ALWAYS AS (normalize_nome(nome)) STORED,
    cpf_mascarado       VARCHAR(14),
    matricula           VARCHAR(20),
    data_ingresso       DATE,
    cargo_id            INTEGER NOT NULL REFERENCES cargos (id),
    orgao_id            INTEGER NOT NULL REFERENCES orgaos (id),
    classe              VARCHAR(10),
    nome_ocorrencia     VARCHAR(200),
    padrao              VARCHAR(10),
    nivel               VARCHAR(10),
    uf                  CHAR(2),
    situacao            VARCHAR(20) NOT NULL,
    remuneracao         NUMERIC(12, 2),
    mes_referencia      DATE,
    tipo_aposentadoria  VARCHAR(80),
    data_aposentadoria  DATE,
    fundamento_legal    VARCHAR(200),
    portaria            VARCHAR(200),
    CONSTRAINT servidores_uf_chk CHECK (uf ~ '^[A-Z]{2}$'),
    CONSTRAINT servidores_situacao_chk CHECK (situacao IN ('ATIVO', 'APOSENTADO')),
    CONSTRAINT servidores_aposentadoria_chk CHECK (
        situacao = 'APOSENTADO'
        OR (tipo_aposentadoria IS NULL AND data_aposentadoria IS NULL
            AND fundamento_legal IS NULL AND portaria IS NULL)
    ),
    CONSTRAINT servidores_remuneracao_chk CHECK (remuneracao >= 0),
    CONSTRAINT servidores_mes_referencia_chk CHECK (mes_referencia = date_trunc('month', mes_referencia))
);

COMMENT ON TABLE servidores IS 'Cadastro unificado de vínculos de servidores ativos e aposentados (uma pessoa pode ter mais de um vínculo).';
COMMENT ON COLUMN servidores.nome_normalizado IS 'Nome em maiúsculas sem acento, para busca exata e por similaridade.';
COMMENT ON COLUMN servidores.classe IS 'Classe do servidor no cargo (arquivo de aposentados).';
COMMENT ON COLUMN servidores.padrao IS 'Padrão do servidor na classe (arquivo de aposentados).';
COMMENT ON COLUMN servidores.nivel IS 'Nível do servidor; NULL quando a fonte traz 000 (arquivo de aposentados).';
COMMENT ON COLUMN servidores.uf IS 'UF de exercício; NULL quando a fonte não informa (aposentados).';
COMMENT ON COLUMN servidores.remuneracao IS 'Remuneração bruta (ativos) ou provento (aposentados) no mês de referência, em R$.';
COMMENT ON COLUMN servidores.mes_referencia IS 'Primeiro dia do mês a que a remuneração se refere, tirado do nome do arquivo (MMAAAA).';
COMMENT ON COLUMN servidores.fundamento_legal IS 'Fundamento legal da aposentadoria.';
COMMENT ON COLUMN servidores.portaria IS 'Portaria que publicou a aposentadoria.';
