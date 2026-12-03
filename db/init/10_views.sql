CREATE OR REPLACE VIEW vw_servidores AS
SELECT
    s.id,
    s.nome,
    s.nome_normalizado,
    s.cpf_mascarado,
    s.matricula,
    s.uf,
    s.situacao,
    s.classe,
    s.padrao,
    s.nivel,
    s.remuneracao,
    s.mes_referencia,
    s.tipo_aposentadoria,
    s.data_aposentadoria,
    s.fundamento_legal,
    s.portaria,
    c.id AS cargo_id,
    c.descricao AS cargo,
    o.id AS orgao_id,
    o.nome AS orgao,
    o.sigla AS orgao_sigla,
    o.uf_sede,
    s.data_ingresso,
    s.nome_ocorrencia
FROM servidores s
JOIN cargos c ON c.id = s.cargo_id
JOIN orgaos o ON o.id = s.orgao_id;