#!/bin/bash
# Quick test runner script for RAG Hybrid Qdrant

set -e

echo "🧪 RAG Hybrid Qdrant Test Suite"
echo "================================"
echo ""

# Check if pytest is installed
if ! command -v pytest &> /dev/null; then
    echo "❌ pytest not found. Installing test dependencies..."
    pip install -r requirements.txt
fi

# Parse command line arguments
case "${1:-all}" in
    "unit")
        echo "Running unit tests only..."
        pytest -m unit -v
        ;;
    "integration")
        echo "Running integration tests..."
        pytest -m integration -v
        ;;
    "fast")
        echo "Running fast tests (excluding slow tests)..."
        pytest -m "not slow" -v
        ;;
    "coverage")
        echo "Running tests with coverage report..."
        pytest --cov --cov-report=term-missing --cov-report=html
        echo ""
        echo "📊 HTML coverage report generated at: htmlcov/index.html"
        ;;
    "watch")
        echo "Running tests in watch mode..."
        if ! command -v pytest-watch &> /dev/null; then
            echo "Installing pytest-watch..."
            pip install pytest-watch
        fi
        pytest-watch
        ;;
    "help")
        echo "Usage: ./run_tests.sh [option]"
        echo ""
        echo "Options:"
        echo "  all          Run all tests (default)"
        echo "  unit         Run unit tests only"
        echo "  integration  Run integration tests only"
        echo "  fast         Run fast tests only (exclude slow tests)"
        echo "  coverage     Run tests with coverage report"
        echo "  watch        Run tests in watch mode (re-run on file changes)"
        echo "  help         Show this help message"
        echo ""
        ;;
    *)
        echo "Running all tests..."
        pytest -v
        ;;
esac

echo ""
echo "✅ Test run complete!"
