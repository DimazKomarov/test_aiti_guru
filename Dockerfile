FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV UV_SYSTEM_PYTHON=1

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    libpq-dev \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir uv

COPY pyproject.toml uv.lock ./
COPY ./src ./src
COPY ./alembic ./alembic
COPY ./alembic.ini .

RUN uv sync --frozen --no-cache

EXPOSE 8000

CMD ["/bin/sh", "-c", "uv run alembic upgrade head && uv run python -m src.seed && uv run uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload"]
