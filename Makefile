.PHONY: test install venv clean

venv:
	python3 -m venv .venv
	. .venv/bin/activate && pip install -e ".[dev]"

install:
	pip install -e ".[dev]"

test:
	python -m pytest -v

clean:
	rm -rf __pycache__ .pytest_cache .mypy_cache *.egg-info dist build
	find . -type d -name __pycache__ -exec rm -rf {} +