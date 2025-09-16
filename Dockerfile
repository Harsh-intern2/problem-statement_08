# Use Python 3.12 slim image as base
FROM python:3.12-slim

# Set working directory
WORKDIR /app

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONPATH=/app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libxml2-dev \
    libxslt1-dev \
    libgdal-dev \
    proj-bin \
    libproj-dev \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker layer caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy source code
COPY src/ ./src/
COPY data/ ./data/
COPY config.ini .

# Create outputs directory
RUN mkdir -p outputs

# Copy documentation (optional)
COPY *.md ./

# Expose port for potential web interface
EXPOSE 8080

# Set default command to run the pipeline
CMD ["python", "src/run_pipeline.py"]

# Alternative commands for different use cases:
# For interactive visualization:
# CMD ["python", "src/visualization/create_enhanced_ui.py"]
# 
# For KML generation:
# CMD ["python", "src/visualization/create_emitter_kml.py"]
# 
# For validation:
# CMD ["python", "src/validation/comprehensive_validation.py"]