# ========= Stage 1: builder =========
FROM python:3.12-slim AS builder

WORKDIR /build

# Speed + clean
RUN pip install --no-cache-dir --upgrade pip

# Build wheels for dependencies (keeps runtime clean)
COPY requirements.txt .
RUN pip wheel --no-cache-dir --wheel-dir /build/wheels -r requirements.txt


# ========= Stage 2: runtime =========
FROM python:3.12-slim AS runtime

WORKDIR /app

# Basic runtime env
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Create a non-root user (professional practice)
RUN useradd -m appuser

# Install deps from wheels only
COPY --from=builder /build/wheels /wheels
RUN pip install --no-cache-dir /wheels/* && rm -rf /wheels

# Copy project
COPY app ./app
COPY requirements.txt .

# Switch to non-root
USER appuser

# Expose default port
EXPOSE 8000

# Start FastAPI (NO --reload in Docker)
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
