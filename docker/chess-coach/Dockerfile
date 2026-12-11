FROM python:3.11-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PATH="/usr/games:${PATH}"

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    nodejs \
    npm \
    git \
    stockfish \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY src/requirements.txt ./src/requirements.txt
RUN pip install -r src/requirements.txt

COPY frontend/package.json frontend/package-lock.json ./frontend/
RUN cd frontend && npm ci

COPY src/ ./src/
COPY frontend/ ./frontend/

COPY docker/chess-coach/entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh && mkdir -p data

EXPOSE 8000 5173

ENTRYPOINT ["/bin/bash", "/entrypoint.sh"]
