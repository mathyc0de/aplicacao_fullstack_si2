# Imagem de serviço único para o Render: a API Flask também serve o frontend.
# Build a partir da raiz do repositório (docker build -t servidores .).
# O docker-compose local continua usando backend/Dockerfile + nginx.
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV FRONTEND_DIR=/app/frontend

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ .
COPY frontend/index.html frontend/index.html
COPY frontend/css frontend/css
COPY frontend/js frontend/js
COPY frontend/assets frontend/assets

EXPOSE 8000

CMD ["gunicorn", "-c", "gunicorn.conf.py", "wsgi:app"]
