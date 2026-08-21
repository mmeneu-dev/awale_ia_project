.PHONY: install test lint typecheck bench play watch clean

VENV := .venv
PYTHON := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

install:
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -e ".[dev]"

test:
	$(VENV)/bin/pytest --cov=awale --cov-report=term-missing

lint:
	$(VENV)/bin/ruff check src tests

typecheck:
	$(VENV)/bin/mypy

bench:
	$(VENV)/bin/awale bench

play:
	$(VENV)/bin/awale play --difficulty medium

watch:
	$(VENV)/bin/awale watch --p1 minimax --p2 greedy

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	rm -rf .pytest_cache .mypy_cache .ruff_cache htmlcov .coverage
