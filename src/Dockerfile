# ===== Builder: instala dependências em um venv =====
FROM python:3.12-slim AS builder

WORKDIR /app

# Evita bytecode e força logs diretos
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    VENV_PATH=/opt/venv

# Cria venv e instala deps
RUN python -m venv $VENV_PATH
ENV PATH="$VENV_PATH/bin:$PATH"

# Instala FastAPI e Uvicorn (servidor ASGI)
RUN pip install --upgrade pip \
 && pip install fastapi uvicorn

# Copia a aplicação (arquivo único)
COPY app.py /app/app.py

# ===== Runtime: imagem final enxuta =====
FROM python:3.12-slim AS runtime

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    VENV_PATH=/opt/venv \
    PATH="/opt/venv/bin:$PATH"

# Copia o venv e a aplicação do builder
COPY --from=builder $VENV_PATH $VENV_PATH
COPY --from=builder /app/app.py /app/app.py

EXPOSE 8000

# Usa o Uvicorn para servir
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
