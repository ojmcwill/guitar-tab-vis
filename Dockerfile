# syntax=docker/dockerfile:1

FROM python:3.11-slim AS base

# Set up working directory
WORKDIR /app

# Builder stage: install dependencies in a venv
FROM base AS builder

# Install build dependencies (if any system deps are needed, add here)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy only requirements.txt first for better cache usage
COPY --link requirements.txt ./

# Create venv and install dependencies using pip cache
RUN --mount=type=cache,target=/root/.cache/pip \
    python -m venv .venv \
    && .venv/bin/pip install --upgrade pip \
    && .venv/bin/pip install -r requirements.txt

# Copy the rest of the application code
COPY --link . .

# Final stage: minimal runtime image
FROM base AS final

# Create a non-root user
RUN useradd -m tabappuser

WORKDIR /app

# Copy the virtual environment from builder
COPY --from=builder /app/.venv /app/.venv

# Copy the application code (excluding .git, .env, etc. via .dockerignore)
COPY --from=builder /app /app

# Set environment so venv is used
ENV PATH="/app/.venv/bin:$PATH"

# Set permissions
RUN chown -R tabappuser:tabappuser /app
USER tabappuser

# Default command: show help (can override with docker run ...)
ENTRYPOINT ["python", "main.py"]

EXPOSE 8000