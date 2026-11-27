# ==============================================================================
# AutoPulse – Vehicle Health Monitoring System
# Production Multi-Stage Dockerfile (Optimized, Secure & Minimal)
# ==============================================================================

# Stage 1: Build & Dependencies
FROM python:3.11-slim AS builder

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN python -m venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Stage 2: Final Runtime Image
FROM python:3.11-slim AS runner

WORKDIR /app

# Install runtime utilities for container healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy isolated virtual environment from builder stage
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Create non-root application user matching Kubernetes securityContext (UID/GID 999)
RUN groupadd -r -g 999 autopulse && useradd -r -u 999 -g autopulse -d /app -s /sbin/nologin autopulse

# Create persistent storage directory for SQLite database
RUN mkdir -p /app/data && chown -R autopulse:autopulse /app/data

# Copy application source code with non-root ownership
COPY --chown=autopulse:autopulse . .

# Set container environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    FLASK_ENV=production \
    PORT=5000

# Expose HTTP service port
EXPOSE 5000

# Container healthcheck probe against /health API endpoint
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Switch to non-root user
USER autopulse

# Run with Gunicorn WSGI server with gthread worker for Flask-SocketIO threading mode
CMD ["gunicorn", "--worker-class", "gthread", "-w", "1", "--threads", "8", "--bind", "0.0.0.0:5000", "wsgi:app"]
