FROM python:3.13-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_PREFERENCE=only-system
WORKDIR /best_catalog
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev
COPY . .
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev && \
    find /best_catalog -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true

FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/best_catalog/.venv/bin:$PATH"
WORKDIR /best_catalog
COPY --from=builder /best_catalog /best_catalog
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*
RUN useradd -m appuser && \
    chown -R appuser:appuser /best_catalog && \
    chmod +x /best_catalog/scripts/docker_entrypoint.sh
USER appuser
EXPOSE 8000
ENTRYPOINT ["/best_catalog/scripts/docker_entrypoint.sh"]
