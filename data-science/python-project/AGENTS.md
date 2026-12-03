# AGENTS.md — project_name

Instructions for AI coding assistants working in this repository.

## Data access policy

The rules below apply to every AI assistant working in this project. They can be relaxed on one
machine by an `AGENTS.local.md` in the project root (gitignored; see `AGENTS.local.md.example`).
Follow it only if it exists and names you as a trusted agent; otherwise these rules apply in full.
Data-use agreements apply to every agent, trusted or not.

## Data rules

- **Never read files in `data/`** — use path constants from `project_name/config.py` in code instead
- **Never include data file contents in responses** — describe schemas and column names only
- **Never suggest committing data files** — they are gitignored by design
- **Never read Jupyter notebooks (`notebooks/*.ipynb`)** — their outputs may contain raw data
- **Never run notebooks** — their output can include data

If uncertain whether something is sensitive, assume it is.

## Project Structure

```
project_name/
├── project_name/        <- Python package
│   ├── config.py        <- All path constants (PROJ_ROOT, DATA_DIR, etc.)
│   └── latex.py         <- latex_macros / write_latex_macros: numbers for papers
├── data/
│   ├── raw/             <- Original, immutable inputs — never modify
│   ├── interim/         <- Intermediate transformations
│   ├── processed/       <- Final analysis-ready data
│   └── external/        <- Third-party reference data
├── notebooks/           <- Jupyter (.ipynb, outputs stripped on commit)
├── models/              <- Trained models (gitignored)
├── reports/figures/     <- Generated figures
├── reports/tables/      <- Generated LaTeX tables and numbers.tex for papers
├── reports/papers/      <- LaTeX papers (manual: reports/papers/README.md)
├── reports/quarto/      <- Quarto site, for progress updates only
└── tests/
```

## Commands

```bash
make format   # ruff format + ruff check --fix
make lint     # ruff check
make test     # pytest
make clean    # remove caches
make export PAGE=progress/<file>.qmd   # one Quarto page as standalone HTML in reports/exports/
make new-paper NAME=<slug>             # start a LaTeX paper in reports/papers/<slug>/
```

## Configuration

All paths are defined in `project_name/config.py` (`PROJ_ROOT`, `DATA_DIR`, `RAW_DATA_DIR`, etc.). Use these constants — never hardcode paths. Credentials go in `.env` (gitignored; loaded by `config.py`). The logger is re-exported from `config.py` via loguru.

## Papers

LaTeX papers live in `reports/papers/<slug>/`; the manual is `reports/papers/README.md`.

- Body text goes in `sections/`; `venues/<journal>.tex` holds only a journal's layout and front matter
- Never edit `rounds/` (frozen versions sent to co-authors), except `ROUND.md` and `feedback/`
- Results quoted in the text come from `reports/tables/numbers.tex`, written by the pipeline with `write_latex_macros` (`project_name/latex.py`; path `TABLES_DIR`); never type a result into the text or edit that file by hand
- Figures are `\includegraphics{<path inside reports/figures/>}`; generated tables are `.tex` files in `reports/tables/`
- `make round` commits and tags; run it only when asked

## Publishing

Never publish the rendered site (`reports/quarto/_site/`) or page exports (`reports/exports/`) anywhere unless explicitly asked.
