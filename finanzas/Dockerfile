FROM python:3.12-slim
WORKDIR /app

# Primero lo que casi nunca cambia: así Docker reutiliza esta capa y reconstruye rápido.
COPY pyproject.toml ./
RUN mkdir -p src/finanzas && touch src/finanzas/__init__.py \
    && pip install --no-cache-dir -e ".[servidor]"

COPY src ./src
COPY web ./web

# Sin permisos de administrador: si alguien entra al contenedor, puede hacer menos daño.
RUN useradd --no-create-home app
USER app

EXPOSE 8000
CMD ["uvicorn", "finanzas.api:app", "--host", "0.0.0.0", "--port", "8000"]
