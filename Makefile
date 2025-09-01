# AI Mobile Automation Framework Makefile

.PHONY: help install install-dev setup test test-unit test-integration test-e2e lint format clean build run docker-build docker-run docker-compose-up docker-compose-down deploy docs serve-docs

# Default target
help:
	@echo "AI Mobile Automation Framework"
	@echo ""
	@echo "Available targets:"
	@echo "  help              Show this help message"
	@echo "  install           Install production dependencies"
	@echo "  install-dev       Install development dependencies"
	@echo "  setup             Complete setup (install + config)"
	@echo "  test              Run all tests"
	@echo "  test-unit         Run unit tests only"
	@echo "  test-integration  Run integration tests only"
	@echo "  test-e2e          Run end-to-end tests only"
	@echo "  lint              Run linting checks"
	@echo "  format            Format code"
	@echo "  clean             Clean up generated files"
	@echo "  build             Build the package"
	@echo "  run               Run the framework server"
	@echo "  docker-build      Build Docker image"
	@echo "  docker-run        Run Docker container"
	@echo "  docker-compose-up Start with Docker Compose"
	@echo "  docker-compose-down Stop Docker Compose"
	@echo "  deploy            Deploy to production"
	@echo "  docs              Build documentation"
	@echo "  serve-docs        Serve documentation locally"

# Installation targets
install:
	pip install -r requirements.txt

install-dev:
	pip install -r requirements.txt
	pip install -e .[dev]
	pre-commit install

setup: install-dev
	@echo "Setting up configuration..."
	@if [ ! -f .env ]; then cp .env.example .env; fi
	@mkdir -p logs reports screenshots data temp
	@echo "Setup complete! Edit .env file with your configuration."

# Testing targets
test:
	pytest

test-unit:
	pytest tests/unit/ -v

test-integration:
	pytest tests/integration/ -v

test-e2e:
	pytest tests/e2e/ -v --slow

test-coverage:
	pytest --cov=src --cov-report=html --cov-report=term-missing

# Code quality targets
lint:
	flake8 src/ tests/
	mypy src/
	black --check src/ tests/
	isort --check-only src/ tests/

format:
	black src/ tests/
	isort src/ tests/

# Cleanup targets
clean:
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf build/ dist/ .coverage htmlcov/ .pytest_cache/
	rm -rf logs/* reports/* screenshots/* temp/*

clean-docker:
	docker system prune -f
	docker volume prune -f

# Build targets
build:
	python setup.py sdist bdist_wheel

build-docs:
	cd docs && make html

# Run targets
run:
	python -m src.main --server

run-cli:
	python -m src.main --test "$(TEST)" --app-package "$(APP)"

run-appium:
	appium --port 4723

# Docker targets
docker-build:
	docker build -t ai-mobile-automation:latest .

docker-run:
	docker run -d \
		--name ai-mobile-automation \
		-p 5000:5000 \
		-p 4723:4723 \
		-v $(PWD)/config:/app/config \
		-v $(PWD)/logs:/app/logs \
		-v $(PWD)/reports:/app/reports \
		-v $(PWD)/screenshots:/app/screenshots \
		ai-mobile-automation:latest

docker-stop:
	docker stop ai-mobile-automation || true
	docker rm ai-mobile-automation || true

docker-logs:
	docker logs -f ai-mobile-automation

# Docker Compose targets
docker-compose-up:
	docker-compose up -d

docker-compose-down:
	docker-compose down

docker-compose-logs:
	docker-compose logs -f

docker-compose-build:
	docker-compose build

# Deployment targets
deploy-local:
	./scripts/deploy.sh local

deploy-docker:
	./scripts/deploy.sh docker

deploy-k8s:
	./scripts/deploy.sh k8s -e production

deploy-aws:
	./scripts/deploy.sh aws -e production

deploy-gcp:
	./scripts/deploy.sh gcp -e production

deploy-azure:
	./scripts/deploy.sh azure -e production

# Development targets
dev-setup: install-dev
	@echo "Installing Appium..."
	npm install -g appium @appium/doctor
	appium driver install uiautomator2
	appium driver install xcuitest
	@echo "Verifying installation..."
	appium-doctor --android

dev-run:
	python -m src.main --server --debug --start-appium

dev-test:
	pytest tests/ -v --tb=short

# Documentation targets
docs:
	sphinx-build -b html docs/ docs/_build/html

serve-docs:
	cd docs/_build/html && python -m http.server 8080

docs-clean:
	rm -rf docs/_build/

# Database targets
db-init:
	python -c "from src.utils.database import DatabaseManager; from src.utils.config_manager import ConfigManager; db = DatabaseManager(ConfigManager()); print('Database initialized')"

db-migrate:
	alembic upgrade head

db-reset:
	rm -f data/automation.db
	$(MAKE) db-init

# Monitoring targets
monitor-start:
	docker-compose up -d prometheus grafana

monitor-stop:
	docker-compose stop prometheus grafana

# Security targets
security-check:
	safety check
	bandit -r src/

# Performance targets
performance-test:
	pytest tests/performance/ -v

benchmark:
	python scripts/benchmark.py

# Release targets
release-patch:
	bump2version patch

release-minor:
	bump2version minor

release-major:
	bump2version major

# Utility targets
check-deps:
	pip-check

update-deps:
	pip-compile requirements.in
	pip-compile requirements-dev.in

install-tools:
	pip install pip-tools safety bandit bump2version

# Environment-specific targets
env-dev:
	export ENVIRONMENT=development && $(MAKE) run

env-staging:
	export ENVIRONMENT=staging && $(MAKE) run

env-prod:
	export ENVIRONMENT=production && $(MAKE) run

# Quick commands
quick-test:
	pytest tests/unit/ -x -v

quick-lint:
	flake8 src/ --select=E9,F63,F7,F82

quick-format:
	black src/ tests/ --fast

# CI/CD targets
ci-test:
	pytest tests/ --junitxml=test-results.xml --cov=src --cov-report=xml

ci-lint:
	flake8 src/ tests/ --format=junit-xml --output-file=lint-results.xml

ci-security:
	safety check --json --output security-results.json
	bandit -r src/ -f json -o bandit-results.json

# Health check
health-check:
	curl -f http://localhost:5000/api/system/health || exit 1

# Variables for customization
PYTHON := python
PIP := pip
DOCKER := docker
DOCKER_COMPOSE := docker-compose

# Include local customizations if they exist
-include Makefile.local
