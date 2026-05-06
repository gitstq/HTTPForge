.PHONY: help install install-dev test test-coverage lint format clean build publish

# Default target
help:
	@echo "HTTPForge - Available Commands:"
	@echo ""
	@echo "  make install       Install HTTPForge"
	@echo "  make install-dev   Install HTTPForge with dev dependencies"
	@echo "  make test          Run all tests"
	@echo "  make test-coverage Run tests with coverage report"
	@echo "  make lint          Run linting checks"
	@echo "  make format        Format code with black"
	@echo "  make clean         Clean build artifacts"
	@echo "  make build         Build distribution packages"
	@echo "  make publish       Publish to PyPI"
	@echo ""

# Installation
install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"

# Testing
test:
	python -m pytest tests/ -v

test-coverage:
	python -m pytest tests/ -v --cov=httpforge --cov-report=html --cov-report=term

# Code quality
lint:
	python -m flake8 httpforge.py --max-line-length=100
	python -m pylint httpforge.py --disable=C,R

format:
	python -m black httpforge.py tests/ --line-length=100

# Build and distribution
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .coverage/
	rm -rf htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete

build: clean
	python -m build

publish: build
	python -m twine upload dist/*

# Development utilities
run:
	python httpforge.py

init:
	python httpforge.py init

list:
	python httpforge.py list

# Quick test requests
quick-get:
	python httpforge.py quick https://httpbin.org/get

quick-post:
	python httpforge.py quick https://httpbin.org/post -X POST -d '{"test":"data"}'
