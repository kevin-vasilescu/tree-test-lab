PY ?= python

.PHONY: test lint examples check

test:
	$(PY) -m pytest --cov=tree_test_lab --cov-report=term-missing

lint:
	ruff check .
	ruff format --check .
	mypy --strict src

examples:
	$(PY) tools/regenerate_examples.py  # writes examples/ (not tracked in v0.1.0)

check:
	$(PY) tools/independent_check.py
	$(PY) tools/check_manifest.py
