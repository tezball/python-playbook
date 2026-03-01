#!/bin/bash

# Flask E-Commerce Demo - Start Script
# Usage: ./start.sh [command]
# Commands:
#   start (default) - Start the application
#   stop            - Stop the application
#   restart         - Restart the application
#   logs            - View application logs
#   build           - Rebuild the Docker image

set -e

COMMAND=${1:-start}

case $COMMAND in
    start)
        echo "Starting Flask E-Commerce Demo..."
        docker compose up -d --build
        echo ""
        echo "Application started!"
        echo "Open http://localhost:5000 in your browser"
        echo ""
        echo "Available endpoints:"
        echo "  - Home Page:      http://localhost:5000/"
        echo "  - Lesson Page:    http://localhost:5000/lesson"
        echo "  - Health Check:   http://localhost:5000/health"
        echo "  - Orders API:     http://localhost:5000/api/orders"
        echo ""

        # Wait for app to be ready
        echo "Waiting for application to be ready..."
        sleep 2

        # Open Chrome to the home page
        echo "Opening browser..."
        if command -v google-chrome &> /dev/null; then
            google-chrome "http://localhost:5000" &> /dev/null &
        elif command -v google-chrome-stable &> /dev/null; then
            google-chrome-stable "http://localhost:5000" &> /dev/null &
        elif command -v chromium &> /dev/null; then
            chromium "http://localhost:5000" &> /dev/null &
        elif command -v xdg-open &> /dev/null; then
            xdg-open "http://localhost:5000" &> /dev/null &
        else
            echo "Could not detect browser. Please open http://localhost:5000 manually."
        fi
        ;;
    stop)
        echo "Stopping Flask E-Commerce Demo..."
        docker compose down
        echo "Application stopped."
        ;;
    restart)
        echo "Restarting Flask E-Commerce Demo..."
        docker compose restart
        echo "Application restarted."
        ;;
    logs)
        docker compose logs -f
        ;;
    build)
        echo "Rebuilding Docker image..."
        docker compose build --no-cache
        echo "Build complete."
        ;;
    *)
        echo "Unknown command: $COMMAND"
        echo "Usage: ./start.sh [start|stop|restart|logs|build]"
        exit 1
        ;;
esac
