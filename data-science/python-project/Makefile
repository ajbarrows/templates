.PHONY: format lint test clean help

## format : run ruff formatter and fix lint issues
format:
	uv run ruff format .
	uv run ruff check --fix .

## lint : check for lint errors
lint:
	uv run ruff check .

## test : run tests
test:
	uv run pytest

## clean : remove build artifacts
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf dist build

KERNEL := $(notdir $(CURDIR))

## create_environment : uv sync and register the Jupyter kernel
.PHONY: create_environment
create_environment:
	uv sync --all-groups
	uv run python -m ipykernel install --user --name $(KERNEL) --display-name "$(KERNEL)"
	@echo ">>> uv environment created. Run commands with:\nuv run python ..."

## register_kernel : register the uv venv as a Jupyter kernel (for Jupyter and Quarto)
.PHONY: register_kernel
register_kernel:
	uv run python -m ipykernel install --user --name $(KERNEL) --display-name "$(KERNEL)"

## nb          : open marimo notebooks in notebooks/
.PHONY: nb
nb:
	uv run marimo edit notebooks/

## nb-check    : lint marimo notebooks
.PHONY: nb-check
nb-check:
	uv run marimo check --ignore-scripts notebooks/

## render      : render the Quarto website using the uv venv
.PHONY: render
render:
	QUARTO_PYTHON=$(CURDIR)/.venv/bin/python quarto render quarto/

## preview     : preview the Quarto website using the uv venv
.PHONY: preview
preview:
	QUARTO_PYTHON=$(CURDIR)/.venv/bin/python quarto preview quarto/


## deploy      : render the Quarto site and publish it to the server
.PHONY: deploy
deploy:
	cd quarto && ./deploy

## deploy-dry  : render and show what deploy would change on the server
.PHONY: deploy-dry
deploy-dry:
	cd quarto && ./deploy --dry-run

## help : show this help message
help:
	@sed -n 's/^## //p' $(MAKEFILE_LIST)

.DEFAULT_GOAL := help
