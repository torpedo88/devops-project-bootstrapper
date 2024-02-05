.PHONY: install test lint clean

install:
	pip install -e ".[dev]"

test:
	pytest -v tests/

lint:
	ruff check bootstrapper/ tests/
	mypy bootstrapper/

clean:
	rm -rf build/ dist/ *.egg-info .pytest_cache __pycache__
