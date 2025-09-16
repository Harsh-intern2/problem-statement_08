@echo off
REM Docker Build and Run Script for Emitter Location Enhancement System
REM Windows Batch version

setlocal enabledelayedexpansion

echo ========================================
echo   Emitter Location Enhancement Docker
echo ========================================
echo.

REM Check if Docker is installed
docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed. Please install Docker first.
    pause
    exit /b 1
)

docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not installed. Please install Docker Compose first.
    pause
    exit /b 1
)

:menu
echo.
echo Select an option:
echo 1) Build Docker image
echo 2) Run pipeline only
echo 3) Generate visualizations
echo 4) Run validation
echo 5) Start web server
echo 6) Run complete workflow
echo 7) Stop all services
echo 8) Exit
echo.
set /p choice="Enter your choice (1-8): "

if "%choice%"=="1" goto build
if "%choice%"=="2" goto pipeline
if "%choice%"=="3" goto visualize
if "%choice%"=="4" goto validate
if "%choice%"=="5" goto webserver
if "%choice%"=="6" goto complete
if "%choice%"=="7" goto stop
if "%choice%"=="8" goto exit
echo [WARNING] Invalid option. Please try again.
goto menu

:build
echo [INFO] Building Docker image...
docker build -t emitter-location-enhancement .
if errorlevel 1 (
    echo [ERROR] Failed to build Docker image
    pause
    goto menu
)
echo [INFO] Docker image built successfully!
goto menu

:pipeline
echo [INFO] Running emitter detection pipeline...
docker run --rm -v "%cd%\data:/app/data" -v "%cd%\outputs:/app/outputs" -v "%cd%\config.ini:/app/config.ini" emitter-location-enhancement python src/run_pipeline.py
echo [INFO] Pipeline execution completed!
goto menu

:visualize
echo [INFO] Generating visualizations...
docker run --rm -v "%cd%\outputs:/app/outputs" emitter-location-enhancement python src/visualization/create_enhanced_ui.py
docker run --rm -v "%cd%\outputs:/app/outputs" emitter-location-enhancement python src/visualization/create_emitter_kml.py
echo [INFO] Visualizations generated successfully!
goto menu

:validate
echo [INFO] Running validation...
docker run --rm -v "%cd%\outputs:/app/outputs" emitter-location-enhancement python src/validation/comprehensive_validation.py
echo [INFO] Validation completed!
goto menu

:webserver
echo [INFO] Starting web server on port 8080...
docker-compose up -d web-server
echo [INFO] Web server started! Access at: http://localhost:8080
echo [INFO] Available files:
echo   - enhanced_emitter_ui.html
echo   - emitter_map.html
echo   - comprehensive_validation_report.html
goto menu

:complete
echo [INFO] Running complete workflow...
docker-compose up emitter-pipeline
docker-compose up visualization kml-generator
docker-compose up validation
echo [INFO] Complete workflow finished!
echo [INFO] Check outputs/ directory for results
goto menu

:stop
echo [INFO] Stopping all services...
docker-compose down
echo [INFO] All services stopped!
goto menu

:exit
echo [INFO] Exiting...
exit /b 0