# Backend Dockerfile for Fashion Agent

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies including SSL libraries
RUN apt-get update && apt-get install -y \
    curl \
    ca-certificates \
    openssl \
    libssl3 \
    && rm -rf /var/lib/apt/lists/* \
    && update-ca-certificates

# Copy dependency files
COPY pyproject.toml ./

# Install Python dependencies using uv
RUN pip install uvicorn uv[standard]
RUN uv sync

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs

# Expose port
EXPOSE 8000


# Run the application with uvicorn
# Use shell form to allow environment variable expansion
CMD ["sh", "-c", "uv run uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}"]