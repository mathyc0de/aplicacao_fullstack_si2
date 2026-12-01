# Consulta a servidores do Executivo Federal

Aplicação full stack para buscar servidores ativos e aposentados do Poder Executivo Federal com base em dados disponibilizados pelo governo.

**Stack**
- frontend: HTML, CSS, JavaScript e Nginx
- backend: Flask e Gunicorn
- banco: PostgreSQL
- orquestração: Docker Compose


**Fontes**
- [aposentados](https://dados.gov.br/dados/conjuntos-dados/gestao-de-pessoas-executivo-federal--aposentados)
- [carreiras/cargos](https://dados.gov.br/dados/conjuntos-dados/gestao-de-pessoas-executivo-federal---carreiras--cargos)

## Uso

Na raiz do projeto:

```bash
docker compose up --build
```

| Serviço | Endereço |
| --- | --- |
| Interface | http://localhost:8080 |
| API | http://localhost:8000 |
| PostgreSQL | `localhost:5433` (`app` / `app` / `servidores`) |

Parar: `docker compose down`. Apagar o banco: `docker compose down -v`.

## API

A busca exige pelo menos um filtro. Paginação: `page` e `limit` (máx. 100).

```
GET /api/servidores?nome=&similar=&cargo=&uf=&orgao=&situacao=&ordenar=remuneracao&ordem=desc&page=1&limit=20
GET /api/servidores/<id>
GET /api/cargos
GET /api/orgaos
GET /api/ufs
GET /api/estatisticas
GET /health
```

`situacao` aceita `ATIVO` ou `APOSENTADO`. `nome` e `similar` não podem ir juntos.
`ordenar` aceita `nome` ou `remuneracao`; `ordem` aceita `asc` ou `desc`.

```
GET /api/servidores?uf=DF&page=1
GET /api/servidores?similar=%SILVA%&limit=20
GET /health
```

A API valida parâmetros, rejeita SQL injection, aplica timeout de consulta e
limita buscas simultâneas (429).

## Importação

Os CSVs oficiais não entram no repositório (`APOSENTADOS_*.csv` e
`CARREIRA_*.txt`, `;`, ISO-8859-1). Sem eles em `db/data/`, o banco sobe com
dados de exemplo. Com os arquivos, recrie o volume:

```bash
docker compose down -v
docker compose up --build
```

A primeira carga da base oficial leva alguns minutos. Se a importação falhar,
o banco permanece com o exemplo. Carga manual: `db/import/load_csv.py`.

## Testes

1. Subir o ambiente e esperar os três serviços ficarem no ar:

```bash
docker compose up --build
```

2. Conferir a API e a interface:

```bash
curl http://localhost:8000/health
curl "http://localhost:8000/api/servidores?uf=DF&limit=5"
```

Abrir http://localhost:8080, buscar por UF, cargo, órgão, nome ou similar
(`%SILVA%`) e mudar de página.

3. Testes unitários (não precisam do Docker):

```bash
cd backend
python3 -m pip install -r requirements.txt
python3 -m pytest
```

4. Carga, com o Compose no ar:

```bash
python3 backend/scripts/load_test.py
```

A saída mostra `ok` (HTTP 200) e `limited` (HTTP 429, limite de sobrecarga).

## Desktop (opcional)

Cliente tkinter fora do Docker, na mesma API:

```bash
cd desktop
python3 -m pip install -r requirements.txt
python3 app.py
```

## Equipe

- Karoline Vieira (KarolineVieiraa) — liderança, Compose e entrega
- Matheus Silveira (mathyc0de) — API Flask
- Lara Letittja (Letittja) — interface web e desktop
- Allan Machado Gonçalves (zAllaNz) — dados e PostgreSQL


