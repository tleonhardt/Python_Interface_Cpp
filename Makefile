.DEFAULT_GOAL := help
.PHONY: help install hooks check test benchmark docs docs-test

help:
	@echo 'make install    Install both native packages and development tools'
	@echo 'make hooks      Install the prek Git hook'
	@echo 'make check      Check the lockfile and run prek on all files'
	@echo 'make test       Build the bindings and run the shared test suite'
	@echo 'make benchmark  Compare the implementations on this machine'
	@echo 'make docs       Preview the Zensical guide locally'
	@echo 'make docs-test  Build the guide with strict validation'

install:
	uv sync --locked

hooks: install
	uv run --locked --no-sync prek install

check: install
	uv lock --check
	uv run --locked --no-sync prek run --all-files

test:
	uv run --locked python -m pytest

benchmark:
	uv run --locked python -m comparison.benchmark

docs:
	uv run --isolated --locked --only-group docs zensical serve -o

docs-test:
	uv run --isolated --locked --only-group docs zensical build --strict
