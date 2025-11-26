FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project files
COPY . .

# Create output directories
RUN mkdir -p experiments outputs submissions

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV NUMBA_CACHE_DIR=/tmp

# Default command
CMD ["python", "main.py", "--help"]
