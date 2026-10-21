# AGENTS.md — project_name

Instructions for AI coding assistants working in this repository.

## Data access policy

The rules below apply to every AI assistant working in this project. They can be relaxed on one
machine by an `AGENTS.local.md` in the project root (gitignored; see `AGENTS.local.md.example`).
Follow it only if it exists and names you as a trusted agent; otherwise these rules apply in full.
Restrictions in `data/SOURCES.md` (the AI access column) and data-use agreements apply to every
agent, trusted or not.

## Data rules

- **Never read files in `data/`** — use path constants from `project_name/config.py` or `R/config.R`
- **Never include data file contents in responses** — describe schemas and column names only
- **Never suggest committing data files** — they are gitignored by design
- **Jupyter notebooks (`notebooks/*.ipynb`) are potentially sensitive** — outputs may contain raw data. marimo notebooks (`notebooks/*.py`) hold no outputs and can be read; their cached outputs in `__marimo__/` cannot
- **Never run notebooks** — their output can include data. `make nb-check` is fine
- **Check `data/SOURCES.md`** for classification, handling requirements and AI access before working with data

If uncertain whether something is sensitive, assume it is.

## Project Structure

```
project_name/
├── project_name/        <- Python package
│   └── config.py        <- Python path constants (PROJ_ROOT, DATA_DIR, etc.)
├── R/
│   ├── config.R         <- R path constants (mirrors config.py via here::here())
│   └── load_data.R      <- R data loading entry point
├── data/
│   ├── raw/             <- Original, immutable inputs — never modify
│   ├── interim/         <- Intermediate transformations
│   ├── processed/       <- Final analysis-ready data
│   └── external/        <- Third-party reference data
├── notebooks/           <- marimo (.py) and Jupyter (.ipynb, outputs stripped on commit)
├── models/              <- Trained models (gitignored)
└── reports/figures/     <- Generated figures
```

## Commands

```bash
make format     # ruff format + ruff check --fix
make lint       # ruff check
make test       # pytest
make nb-check   # marimo check
make r-restore  # renv::restore()
make clean      # remove caches
```

## Configuration

Python paths: `project_name/config.py`. R paths: `R/config.R` (identical structure, both project-relative). Keep them in sync. Credentials go in `.env` (gitignored; loaded by `config.py`).

## Publishing

`quarto/deploy` publishes the site to a web server. Never run it (or `make deploy`) unless explicitly asked.
