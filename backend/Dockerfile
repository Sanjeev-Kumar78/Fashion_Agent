# Backend Dockerfile for Fashion Agent
# Optimized for Railway deployment with uv package manager

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install uv package manager
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:${PATH}"

# Copy dependency files
COPY pyproject.toml ./

# Install Python dependencies using uv
RUN uv pip install --system --no-cache -r pyproject.toml

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p logs

# Expose port (Railway/Docker will set PORT env variable)
EXPOSE 8000


# Run the application with uvicorn
# Use shell form to allow environment variable expansion
CMD uvicorn app:app --host 0.0.0.0 --port ${PORT:-8000}