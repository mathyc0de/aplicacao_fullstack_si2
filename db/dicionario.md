# Dicionário sintetizado

Campos usados na aplicação, alinhados aos arquivos de aposentados
(`APOSENTADOS_MMAAAA.csv`, 18 colunas, sem cabeçalho) e de carreiras
(`CARREIRA_MMAAAA.txt`, 8 colunas, com cabeçalho) do dados.gov.br. Cada linha
de `servidores` é um **vínculo**: uma pessoa que acumula cargos aparece uma
vez por cargo.

| Campo | Origem | Uso |
| --- | --- | --- |
| nome | NOME | Busca exata e similaridade |
| nome_normalizado | derivado (coluna `GENERATED`) | Índice e `LIKE` |
| cpf_mascarado | CPF | Exibição |
| matricula | MATRICULA (aposentados) | Exibição |
| cargo | descrição do cargo | Filtro de cargo |
| classe | CLASSE (aposentados) | Detalhe do vínculo |
| padrao | PADRAO (aposentados) | Detalhe do vínculo |
| nivel | NIVEL (aposentados); `000` vira `NULL` | Detalhe do vínculo |
| orgao | órgão de lotação / atuação | Filtro de instituição |
| uf | UF da UPAG (carreiras) ou UF mais comum do órgão | Filtro de estado; `NULL` para aposentados |
| situacao | derivado do arquivo de origem | ATIVO ou APOSENTADO |
| remuneracao | valor da remuneração (ativos) / provento (aposentados) | Exibição, em R$ |
| mes_referencia | `MMAAAA` do nome do arquivo | Mês a que a remuneração se refere |
| tipo_aposentadoria | TIPO_APOSENTADORIA | Detalhe do inativo |
| data_aposentadoria | DT_INATIVIDADE | Detalhe do inativo |
| fundamento_legal | FUNDAMENTO_LEGAL (aposentados) | Detalhe do inativo |
| portaria | PORTARIA (aposentados) | Detalhe do inativo |

## Campos das fontes que não são importados

- Código da carreira e código do órgão de vinculação: são códigos sem
  descrição nos arquivos.
- REFERENCIA (sempre `00`), nome da ocorrência e data de ingresso.
- Mês de referência do arquivo de carreiras: traz só o mês, sem o ano; o mês
  é tirado do nome do arquivo.

## Linhas descartadas na carga

- Subtotais do arquivo de carreiras (`TOTAL DA CARREIRA 001:`, `TOTAL GERAL:`).
- Linha de cabeçalho, quando existir, e linhas sem nome.

## Limitações conhecidas

- O arquivo de aposentados não informa UF: esses registros ficam com `uf`
  `NULL` e não aparecem em buscas filtradas por estado.
- `classe`, `padrao`, `nivel`, `fundamento_legal` e `portaria` só existem
  para aposentados; `portaria` vem vazia na grande maioria dos registros.
- Cerca de 0,7% dos vínculos ativos têm remuneração R$ 0,00 na fonte; o valor
  é exibido como veio. A remuneração é bruta e pode incluir valores
  eventuais do mês, como atrasados.
- A jornada aparece apenas embutida no nome de alguns cargos (`MEDICO - 24H`).
