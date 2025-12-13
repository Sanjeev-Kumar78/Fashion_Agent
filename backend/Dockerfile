# Backend Dockerfile for Fashion Agent
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy dependency files (pyproject or requirements)
COPY pyproject.toml ./ 

# Copy the whole app (after copying dependency file so docker cache works)
COPY . .

# Install dependencies: use uv sync if you rely on uv managing deps,
# but ensure uvicorn is installed too. Using pip to ensure uvicorn is available.
RUN pip install --no-cache-dir uvicorn[standard] \
    && pip install --no-cache-dir uv[standard] || true \
    && uv sync || true

# Expose default port
ENV PORT=8000
EXPOSE 8000

# Entrypoint script ensures $PORT expansion and uses exec so uvicorn receives signals
COPY docker-entrypoint.sh /usr/local/bin/docker-entrypoint.sh
RUN chmod +x /usr/local/bin/docker-entrypoint.sh

# JSON form for CMD is recommended; this runs the entrypoint script
CMD ["/usr/local/bin/docker-entrypoint.sh"]