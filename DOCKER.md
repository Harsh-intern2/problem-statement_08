# Docker Deployment Guide

This guide explains how to build and run the Emitter Location Enhancement System using Docker.

## 🐳 Quick Start

### Prerequisites
- Docker Engine 20.10+
- Docker Compose 2.0+
- 4GB+ available RAM
- 2GB+ available disk space

### Option 1: Automated Scripts
```bash
# Linux/macOS
chmod +x docker-deploy.sh
./docker-deploy.sh

# Windows
docker-deploy.bat
```

### Option 2: Manual Commands
```bash
# Build the image
docker build -t emitter-location-enhancement .

# Run complete pipeline
docker run --rm \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/outputs:/app/outputs \
  emitter-location-enhancement
```

## 🏗️ Architecture

### Docker Services
- **emitter-pipeline**: Main ML pipeline execution
- **visualization**: HTML map generation
- **kml-generator**: KML file creation for Google Earth
- **validation**: Performance metrics and validation
- **web-server**: Nginx server for viewing results

### Volume Mounts
- `./data` → `/app/data`: Input observation data
- `./outputs` → `/app/outputs`: Generated results and visualizations
- `./config.ini` → `/app/config.ini`: Configuration file

## 📋 Available Commands

### Docker Compose Commands
```bash
# Run complete workflow
docker-compose up

# Run specific services
docker-compose up emitter-pipeline
docker-compose up visualization
docker-compose up validation

# Run with web server
docker-compose up -d web-server

# Stop all services
docker-compose down

# View logs
docker-compose logs emitter-pipeline
```

### Individual Docker Commands
```bash
# Pipeline execution
docker run --rm \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/outputs:/app/outputs \
  -v $(pwd)/config.ini:/app/config.ini \
  emitter-location-enhancement \
  python src/run_pipeline.py

# Generate HTML visualization
docker run --rm \
  -v $(pwd)/outputs:/app/outputs \
  emitter-location-enhancement \
  python src/visualization/create_enhanced_ui.py

# Generate KML file
docker run --rm \
  -v $(pwd)/outputs:/app/outputs \
  emitter-location-enhancement \
  python src/visualization/create_emitter_kml.py

# Run validation
docker run --rm \
  -v $(pwd)/outputs:/app/outputs \
  emitter-location-enhancement \
  python src/validation/comprehensive_validation.py
```

## 🌐 Web Interface

Start the web server to view results in your browser:

```bash
docker-compose up -d web-server
```

Access at: http://localhost:8080

Available visualizations:
- `enhanced_emitter_ui.html` - Professional target-style interface
- `emitter_map.html` - Basic emitter map
- `comprehensive_validation_report.html` - Validation metrics

## 🔧 Configuration

### Environment Variables
```yaml
environment:
  - PYTHONUNBUFFERED=1
  - PIPELINE_MODE=full
  - LOG_LEVEL=INFO
```

### Custom Configuration
Edit `config.ini` to customize:
- Data file paths
- Clustering parameters
- Output directories
- Validation settings

## 📊 Expected Outputs

After running the pipeline, check the `outputs/` directory:

```
outputs/
├── train_clustered.csv           # Classified observation data
├── enhanced_emitter_ui.html      # Interactive visualization
├── emitter_locations.kml         # Google Earth file
├── emitter_map.html             # Basic map
└── comprehensive_validation_report.html  # Performance metrics
```

## 🚀 Performance Optimization

### Resource Allocation
```bash
# Increase memory limit
docker run --memory=8g emitter-location-enhancement

# Use multiple CPUs
docker run --cpus=4 emitter-location-enhancement
```

### Build Optimization
```bash
# Build with no cache
docker build --no-cache -t emitter-location-enhancement .

# Multi-stage build (future enhancement)
docker build --target production -t emitter-location-enhancement .
```

## 🧪 Testing

### Smoke Test
```bash
# Quick pipeline test
docker run --rm emitter-location-enhancement python -c "import src.run_pipeline; print('✅ Import successful')"

# Full test with sample data
./docker-deploy.sh pipeline
```

### Validation
```bash
# Run comprehensive validation
docker-compose up validation

# Check validation report
open outputs/comprehensive_validation_report.html
```

## 🔍 Troubleshooting

### Common Issues

**Build Fails**
```bash
# Clear Docker cache
docker system prune -a

# Check disk space
docker system df
```

**Permission Errors**
```bash
# Fix volume permissions (Linux/macOS)
sudo chown -R $USER:$USER outputs/

# Run with user mapping
docker run --user $(id -u):$(id -g) ...
```

**Memory Issues**
```bash
# Check container stats
docker stats

# Increase Docker memory limit in Docker Desktop
```

### Debugging
```bash
# Interactive container
docker run -it --entrypoint /bin/bash emitter-location-enhancement

# View container logs
docker logs <container_id>

# Check running containers
docker ps -a
```

## 🔐 Security Considerations

### Image Security
- Base image: `python:3.12-slim` (minimal attack surface)
- No root user execution in production
- Read-only file system for sensitive data

### Network Security
- Web server only exposes port 8080
- No external network access required for pipeline
- Volume mounts restricted to project directory

## 📈 Monitoring

### Health Checks
```bash
# Check container health
docker inspect --format='{{.State.Health.Status}}' <container_id>

# Monitor resource usage
docker stats --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}"
```

### Logging
```bash
# View real-time logs
docker-compose logs -f emitter-pipeline

# Export logs
docker logs <container_id> > pipeline.log 2>&1
```

## 🚀 Production Deployment

### Docker Swarm
```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.yml emitter-stack
```

### Kubernetes
```yaml
# Example deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: emitter-pipeline
spec:
  replicas: 1
  selector:
    matchLabels:
      app: emitter-pipeline
  template:
    metadata:
      labels:
        app: emitter-pipeline
    spec:
      containers:
      - name: pipeline
        image: emitter-location-enhancement:latest
        resources:
          requests:
            memory: "2Gi"
            cpu: "1"
          limits:
            memory: "4Gi"
            cpu: "2"
```

## 📞 Support

For issues with Docker deployment:
1. Check the troubleshooting section
2. Review container logs: `docker logs <container_id>`
3. Verify system requirements and available resources
4. Test with minimal configuration first

---

**Docker Version**: Compatible with Docker 20.10+  
**Last Updated**: September 2025  
**Author**: Emitter Location Enhancement Team