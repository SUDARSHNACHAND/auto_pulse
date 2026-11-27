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

# Create non-root application user matching Kubernetes securityContext (UID/GID 999)
RUN groupadd -r -g 999 autopulse && useradd -r -u 999 -g autopulse -d /app -s /sbin/nologin autopulse

WORKDIR /app

# Install runtime utilities for container healthchecks
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy isolated virtual environment from builder stage
COPY --from=builder /opt/venv /opt/venv
ENV PATH="/opt/venv/bin:$PATH"

# Copy application source code with non-root ownership
COPY --chown=autopulse:autopulse . .

# Ensure /app and /app/data directory inodes are writable by non-root user autopulse (UID 999)
RUN mkdir -p /app/data && chown autopulse:autopulse /app /app/data

# Set container environment variables (default SQLite inside writable /app/data volume)
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    FLASK_ENV=production \
    DATABASE_URL=sqlite:////app/data/autopulse.db \
    PORT=5000

# Expose HTTP service port
EXPOSE 5000

# Container healthcheck probe against /health API endpoint (supports dynamic cloud $PORT)
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD sh -c 'curl -fsS "http://localhost:${PORT:-5000}/health" || exit 1'

# Switch to non-root user
USER autopulse

# Run with Gunicorn gthread worker + simple-websocket (respects dynamic $PORT for Render/cloud hosts)
CMD ["sh", "-c", "exec gunicorn --worker-class gthread -w 1 --threads 50 --access-logfile - --error-logfile - --bind 0.0.0.0:${PORT:-5000} wsgi:app"]
