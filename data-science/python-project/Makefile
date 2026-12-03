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

## render      : render the Quarto website using the uv venv
.PHONY: render
render:
	QUARTO_PYTHON=$(CURDIR)/.venv/bin/python quarto render reports/quarto/

## preview     : preview the Quarto website using the uv venv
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

## help : show this help message
help:
	@sed -n 's/^## //p' $(MAKEFILE_LIST)

.DEFAULT_GOAL := help
