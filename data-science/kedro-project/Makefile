.PHONY: format lint test clean help

VIZ_DIR := reports/quarto/pipeline/viz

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

## kernel       : register the Kedro Jupyter kernel for VS Code (loads catalog, context, session, pipelines)
.PHONY: kernel
kernel:
	uv run kedro jupyter setup

## render       : export the pipeline graph and render the Quarto site
.PHONY: render
render: viz-build
	QUARTO_PYTHON=$(CURDIR)/.venv/bin/python quarto render reports/quarto/

## preview      : preview the Quarto site
.PHONY: preview
preview:
	QUARTO_PYTHON=$(CURDIR)/.venv/bin/python quarto preview reports/quarto/

## export       : export one Quarto page as a standalone HTML file (make export PAGE=progress/<file>.qmd)
.PHONY: export
export:
	@test -n "$(PAGE)" || { echo "Usage: make export PAGE=progress/<file>.qmd" >&2; exit 1; }
	reports/quarto/export.py $(PAGE)

## new-paper    : start a LaTeX paper in reports/papers/<NAME>/ (make new-paper NAME=aim1-main)
.PHONY: new-paper
new-paper:
	@test -n "$(NAME)" || { echo "Usage: make new-paper NAME=<slug>" >&2; exit 1; }
	reports/papers/paper new $(NAME)

## help         : show this help message
help:
	@sed -n 's/^## //p' $(MAKEFILE_LIST)

.DEFAULT_GOAL := help
