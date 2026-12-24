FROM python:3.12-slim

WORKDIR /app

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PIP_NO_CACHE_DIR=1
ENV EMBEDDING_BACKEND=onnx

RUN apt-get update && \
    apt-get install -y --no-install-recommends \
    git \
    libgomp1 \
    ca-certificates && \
    rm -rf /var/lib/apt/lists/*

COPY requirements-cloud.txt .

RUN pip install --no-cache-dir \
    -r requirements-cloud.txt

COPY backend ./backend

CMD ["sh", "-c", "exec uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]