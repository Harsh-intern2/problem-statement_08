#!/bin/bash

# Docker Build and Run Script for Emitter Location Enhancement System
# This script provides easy commands for building and running the Docker containers

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}  $1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

# Check if Docker is installed
check_docker() {
    if ! command -v docker &> /dev/null; then
        print_error "Docker is not installed. Please install Docker first."
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose is not installed. Please install Docker Compose first."
        exit 1
    fi
}

# Build Docker image
build_image() {
    print_header "Building Docker Image"
    print_status "Building emitter-location-enhancement image..."
    
    docker build -t emitter-location-enhancement . || {
        print_error "Failed to build Docker image"
        exit 1
    }
    
    print_status "Docker image built successfully!"
}

# Run complete pipeline
run_pipeline() {
    print_header "Running Complete Pipeline"
    print_status "Starting emitter detection pipeline..."
    
    docker run --rm \
        -v "$(pwd)/data:/app/data" \
        -v "$(pwd)/outputs:/app/outputs" \
        -v "$(pwd)/config.ini:/app/config.ini" \
        emitter-location-enhancement \
        python src/run_pipeline.py
    
    print_status "Pipeline execution completed!"
}

# Run visualization
run_visualization() {
    print_header "Generating Visualizations"
    print_status "Creating enhanced UI and KML files..."
    
    # HTML Visualization
    docker run --rm \
        -v "$(pwd)/outputs:/app/outputs" \
        emitter-location-enhancement \
        python src/visualization/create_enhanced_ui.py
    
    # KML Generation
    docker run --rm \
        -v "$(pwd)/outputs:/app/outputs" \
        emitter-location-enhancement \
        python src/visualization/create_emitter_kml.py
    
    print_status "Visualizations generated successfully!"
}

# Run validation
run_validation() {
    print_header "Running Validation"
    print_status "Performing comprehensive validation..."
    
    docker run --rm \
        -v "$(pwd)/outputs:/app/outputs" \
        emitter-location-enhancement \
        python src/validation/comprehensive_validation.py
    
    print_status "Validation completed!"
}

# Start web server
start_webserver() {
    print_header "Starting Web Server"
    print_status "Starting Nginx web server on port 8080..."
    
    docker-compose up -d web-server
    
    print_status "Web server started! Access visualizations at: http://localhost:8080"
    print_status "Available files:"
    print_status "  - enhanced_emitter_ui.html"
    print_status "  - emitter_map.html"
    print_status "  - comprehensive_validation_report.html"
}

# Stop all services
stop_services() {
    print_header "Stopping Services"
    print_status "Stopping all Docker containers..."
    
    docker-compose down
    
    print_status "All services stopped!"
}

# Run complete workflow using docker-compose
run_complete_workflow() {
    print_header "Running Complete Workflow"
    print_status "Executing pipeline, visualization, and validation..."
    
    # Run pipeline
    docker-compose up emitter-pipeline
    
    # Run visualization
    docker-compose up visualization kml-generator
    
    # Run validation
    docker-compose up validation
    
    print_status "Complete workflow finished!"
    print_status "Check outputs/ directory for results"
}

# Interactive mode
interactive_mode() {
    print_header "Emitter Location Enhancement - Docker Manager"
    
    while true; do
        echo ""
        echo "Select an option:"
        echo "1) Build Docker image"
        echo "2) Run pipeline only"
        echo "3) Generate visualizations"
        echo "4) Run validation"
        echo "5) Start web server"
        echo "6) Run complete workflow"
        echo "7) Stop all services"
        echo "8) Exit"
        echo ""
        read -p "Enter your choice (1-8): " choice
        
        case $choice in
            1) build_image ;;
            2) run_pipeline ;;
            3) run_visualization ;;
            4) run_validation ;;
            5) start_webserver ;;
            6) run_complete_workflow ;;
            7) stop_services ;;
            8) print_status "Exiting..."; exit 0 ;;
            *) print_warning "Invalid option. Please try again." ;;
        esac
    done
}

# Main script logic
main() {
    check_docker
    
    case "${1:-interactive}" in
        "build")
            build_image
            ;;
        "pipeline")
            build_image
            run_pipeline
            ;;
        "visualize")
            run_visualization
            ;;
        "validate")
            run_validation
            ;;
        "webserver")
            start_webserver
            ;;
        "complete")
            build_image
            run_complete_workflow
            ;;
        "stop")
            stop_services
            ;;
        "interactive"|"")
            interactive_mode
            ;;
        *)
            echo "Usage: $0 [build|pipeline|visualize|validate|webserver|complete|stop|interactive]"
            echo ""
            echo "Commands:"
            echo "  build      - Build Docker image"
            echo "  pipeline   - Build and run pipeline"
            echo "  visualize  - Generate visualizations"
            echo "  validate   - Run validation"
            echo "  webserver  - Start web server"
            echo "  complete   - Run complete workflow"
            echo "  stop       - Stop all services"
            echo "  interactive - Interactive mode (default)"
            exit 1
            ;;
    esac
}

# Run main function
main "$@"