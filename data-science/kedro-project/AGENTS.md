# AGENTS.md — project_name

Instructions for AI coding assistants working in this repository.

## Data access policy

The rules below apply to every AI assistant working in this project. They can be relaxed on one
machine by an `AGENTS.local.md` in the project root (gitignored; see `AGENTS.local.md.example`).
Follow it only if it exists and names you as a trusted agent; otherwise these rules apply in full.
Data-use agreements apply to every agent, trusted or not.

## Data rules

- **Never read files in `data/`** — refer to datasets by their name in `conf/base/catalog.yml`
- **Never read `conf/local/`** — it holds credentials
- **Never run `kedro run`, `make run`, or notebooks** — their output and logs can include data. `make test`, `make lint` and `kedro pipeline create` are fine
- **Never include data file contents in responses** — describe schemas and column names only
- **Never suggest committing data files** — they are gitignored by design
- **Never enable Kedro-Viz previews** (`--include-previews`, or `preview` metadata in the catalog) — they would put data on the Quarto site
- **Never read Jupyter notebooks (`notebooks/*.ipynb`)** — their outputs may contain raw data

If uncertain whether something is sensitive, assume it is.

## Project Structure

```
project_name/
├── conf/
│   ├── base/catalog.yml      <- Every dataset: name, type, path
│   ├── base/parameters*.yml  <- Pipeline parameters (shown on the published Pipeline page)
│   └── local/                <- Credentials (gitignored)
├── src/project_name/
│   ├── pipelines/<name>/     <- nodes.py (plain functions) + pipeline.py (wiring)
│   ├── pipeline_registry.py  <- Kedro-owned; finds pipelines automatically
│   └── settings.py           <- Kedro-owned
├── data/{raw,interim,processed,external}/   <- raw is immutable
├── notebooks/                <- Jupyter (.ipynb, outputs stripped on commit)
├── reports/figures/          <- Figures; shown in the Quarto site via reports/quarto/figures
├── reports/tables/           <- Generated LaTeX tables and numbers.tex for papers
├── reports/papers/           <- LaTeX papers (manual: reports/papers/README.md)
├── reports/quarto/           <- Quarto site, for progress updates only (progress/, plus pipeline/ Kedro-Viz page)
└── tests/
```

Kedro-owned files (`src/project_name/{__init__,__main__,settings,pipeline_registry}.py`, `tests/test_run.py`, `conf/README.md`) match `kedro new` output; leave them as generated unless there is a reason to change them.

## Commands

```bash
make format     # ruff format + ruff check --fix
make lint       # ruff check
make test       # pytest
make viz-build  # export the pipeline graph to reports/quarto/pipeline/viz/
make export PAGE=progress/<file>.qmd   # one Quarto page as standalone HTML in reports/exports/
uv run kedro pipeline create <name>   # scaffold a new pipeline
make new-paper NAME=<slug>            # start a LaTeX paper in reports/papers/<slug>/
```

## Conventions

- New datasets go in `conf/base/catalog.yml`, using the existing `data/` layout; never hardcode paths in nodes
- Nodes are pure functions: data in, data out; no file I/O inside nodes
- Figures: a `matplotlib.MatplotlibDataset` entry with `filepath: reports/figures/<name>.png`
- Numbers for papers: a node returns `latex_macros({...})` (`src/project_name/latex.py`), saved by a `text.TextDataset` entry with `filepath: reports/tables/numbers.tex`

## Papers

LaTeX papers live in `reports/papers/<slug>/`; the manual is `reports/papers/README.md`.

- Body text goes in `sections/`; `venues/<journal>.tex` holds only a journal's layout and front matter
- Never edit `rounds/` (frozen versions sent to co-authors), except `ROUND.md` and `feedback/`
- Results quoted in the text come from `reports/tables/numbers.tex`, written by the pipeline with a node using `latex_macros` (see Conventions); never type a result into the text or edit that file by hand
- Figures are `\includegraphics{<path inside reports/figures/>}`; generated tables are `.tex` files in `reports/tables/`
- `make round` commits and tags; run it only when asked

## Publishing

Never publish the rendered site (`reports/quarto/_site/`) or page exports (`reports/exports/`) anywhere unless explicitly asked.
