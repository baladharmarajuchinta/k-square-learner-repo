<<<<<<< HEAD
FROM python:3.12-slim AS builder
 
WORKDIR /app
 
ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1
 
RUN python -m venv /opt/venv
 
ENV PATH="/opt/venv/bin:$PATH"
 
COPY requirements.txt .
 
RUN pip install --no-cache-dir -r requirements.txt
 
 
# Stage 2: Runtime image
FROM python:3.12-slim AS runtime
 
WORKDIR /app
 
ENV PATH="/opt/venv/bin:$PATH" \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
 
COPY --from=builder /opt/venv /opt/venv
 
RUN groupadd --gid 10001 appuser && \
    useradd --uid 10001 --gid 10001 \
    --create-home --shell /usr/sbin/nologin appuser
 
COPY --chown=appuser:appuser app ./app
COPY --chown=appuser:appuser scripts ./scripts
 
USER appuser
 
EXPOSE 8000
 
HEALTHCHECK --interval=30s --timeout=5s \
    --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health')"
 
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
=======
# Day 1 solution: a production-ready image.

# Stage 1: build. Has pip and build tools; none of it reaches the final image.
FROM python:3.12-slim AS build
WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Stage 2: run. Only Python, the installed packages and our code.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
WORKDIR /app

COPY --from=build /install /usr/local
COPY app ./app
COPY scripts ./scripts

# Run as an ordinary user, never as root.
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 8000

# Docker calls /health every 30 seconds. The slim image has no curl, so we use Python.
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health', timeout=2)" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
>>>>>>> upstream/main
