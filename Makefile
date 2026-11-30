.PHONY: up down test load-test desktop reset-db neon-init neon-reset neon-import

up:
	docker compose up --build

down:
	docker compose down

test:
	cd backend && python3 -m pytest

load-test:
	python3 backend/scripts/load_test.py

desktop:
	cd desktop && python3 app.py
reset-db:
	docker compose down -v

# Deploy (Neon): exigem DATABASE_URL exportada no shell, nunca no repositório.
neon-init:
	./db/neon_init.sh

neon-reset:
	./db/neon_init.sh --reset

# Roda o importador dentro da imagem do backend (já tem psycopg).
neon-import:
	docker build -q -t si2-backend ./backend
	docker run --rm -v "$(CURDIR)/db:/db:ro" -e DATABASE_URL si2-backend \
		python /db/import/load_csv.py --replace \
		--aposentados /db/data/APOSENTADOS_012017.csv \
		--carreiras /db/data/CARREIRA_012017.txt
