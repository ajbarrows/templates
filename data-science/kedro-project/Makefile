.PHONY: format lint test clean help

KERNEL := $(notdir $(CURDIR))
VIZ_DIR := quarto/pipeline/viz

## format       : run ruff formatter and fix lint issues
format:
	uv run ruff format .
	uv run ruff check --fix .

## lint         : check for lint errors
lint:
	uv run ruff check .

## test         : run tests
test:
	uv run pytest

## clean        : remove build artifacts
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".ruff_cache" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	find . -type d -name "*.egg-info" -exec rm -rf {} +
	rm -rf dist build

## run          : run the default Kedro pipeline
.PHONY: run
run:
	uv run kedro run

## viz          : open Kedro-Viz locally (interactive)
.PHONY: viz
viz:
	uv run kedro viz run

## viz-build    : export the pipeline graph (no data previews) into the Quarto site
.PHONY: viz-build
viz-build:
	rm -rf build
	uv run kedro viz build
	rm -rf $(VIZ_DIR)
	mv build $(VIZ_DIR)

## nb           : open marimo notebooks in notebooks/
.PHONY: nb
nb:
	uv run marimo edit notebooks/

## nb-check     : lint marimo notebooks
.PHONY: nb-check
nb-check:
	uv run marimo check --ignore-scripts notebooks/

## kernel       : register the uv venv as a Jupyter kernel (for Jupyter and Quarto)
.PHONY: kernel
kernel:
	uv run python -m ipykernel install --user --name $(KERNEL) --display-name "$(KERNEL)"

## render       : export the pipeline graph and render the Quarto site
.PHONY: render
render: viz-build
	QUARTO_PYTHON=$(CURDIR)/.venv/bin/python quarto render quarto/

## preview      : preview the Quarto site
.PHONY: preview
preview:
	QUARTO_PYTHON=$(CURDIR)/.venv/bin/python quarto preview quarto/

## deploy       : export the pipeline graph, render the site and publish it
.PHONY: deploy
deploy: viz-build
	cd quarto && ./deploy

## deploy-dry   : as deploy, but only show what would change on the server
.PHONY: deploy-dry
deploy-dry: viz-build
	cd quarto && ./deploy --dry-run

## help         : show this help message
help:
	@sed -n 's/^## //p' $(MAKEFILE_LIST)

.DEFAULT_GOAL := help
