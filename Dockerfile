FROM python:3.14-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PIP_NO_CACHE_DIR=1

# Instalar dependencias de la plataforma web
COPY requirements.txt requirements-web.txt ./

RUN python -m pip install --upgrade pip && \
    python -m pip install -r requirements-web.txt -c requirements.txt && \
    python -m pip check

# Copiar el codigo de la aplicacion
COPY backend/ ./backend/
COPY frontend/ ./frontend/
COPY src/ ./src/

# Crear directorios y usuario sin privilegios
RUN useradd --create-home --uid 10001 fraudlens && \
    mkdir -p /app/models /app/reports && \
    chown -R fraudlens:fraudlens /app

USER fraudlens

# Puerto de la aplicacion
EXPOSE 8000

# Iniciar el servidor FastAPI
CMD ["python", "-m", "uvicorn", "backend.api:app", "--host", "0.0.0.0", "--port", "8000"]