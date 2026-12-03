# project_name

A [Kedro](https://docs.kedro.org) project. Datasets are declared in `conf/base/catalog.yml`,
processing steps are plain Python functions wired into pipelines under `src/project_name/pipelines/`,
and progress updates are written in the Quarto site in `reports/quarto/`.

## Setup

```bash
uv sync         # install dependencies into .venv
make kernel     # register the Kedro Jupyter kernel (for VS Code)
```

## Usage

```bash
make help       # show all commands
make run        # run the default pipeline (uv run kedro run)
make viz        # explore the pipeline graph locally
make test       # run tests
make format     # format code with ruff
make render     # export the pipeline graph and render the Quarto progress site
make export PAGE=progress/<file>.qmd   # one page as a standalone HTML file in reports/exports/
make new-paper NAME=<slug>             # start a LaTeX paper (manual: reports/papers/README.md)
```

### Adding a pipeline

```bash
uv run kedro pipeline create preprocess
```

This creates `src/project_name/pipelines/preprocess/` (`nodes.py`, `pipeline.py`),
`conf/base/parameters_preprocess.yml` and a test stub. Write functions in `nodes.py`, connect them
in `pipeline.py` by dataset name, and declare any dataset that should be saved to disk in
`conf/base/catalog.yml`. Pipelines are registered automatically; `kedro run --pipeline preprocess`
runs one on its own.

### Notebooks

Notebooks live in `notebooks/` and use Kedro's Jupyter integration. `make kernel` registers a
`kedro_<package>` kernel that loads the `kedro.ipython` extension, so every notebook starts with
`catalog`, `context`, `session` and `pipelines` defined; `catalog.load("<name>")` loads a dataset.
In VS Code, open a notebook and choose **Select Kernel → Jupyter Kernel… → Kedro (<package>)**
(reload the window if it isn't listed yet). Run `%reload_kedro` after changing
`conf/` or the pipelines. Outputs are stripped on commit by nbstripout.

When code in a notebook settles, move it into a pipeline's `nodes.py`.

### Pipeline page on the Quarto site

`make viz-build` exports the pipeline graph with `kedro viz build` into `reports/quarto/pipeline/viz/`,
which the site's **Pipeline** page shows. `make render` runs it first. The export
holds the pipeline's structure, node source code and parameter values, but no data, as long as
dataset previews stay off.

## Data security

- `data/`, `conf/local/` (credentials), and `.viz/` are
  gitignored
- `AGENTS.md` gives AI assistants the data rules; `AGENTS.local.md` (gitignored, see
  `AGENTS.local.md.example`) can trust specific local agents on one machine
- Kedro asks for telemetry consent on first run and saves the answer in `.telemetry` (gitignored)

## Project Structure

```
├── conf/
│   ├── base/           <- catalog.yml, parameters*.yml (committed)
│   └── local/          <- credentials (gitignored)
├── data/
│   ├── raw/            <- Original, immutable data
│   ├── interim/        <- Intermediate, transformed data
│   ├── processed/      <- Final datasets for modeling
│   └── external/       <- Data from third-party sources
├── models/             <- Trained models and predictions
├── notebooks/          <- Jupyter notebooks (outputs stripped on commit)
├── reports/
│   ├── figures/        <- Generated figures
│   ├── tables/         <- Generated LaTeX tables and numbers.tex for papers
│   ├── papers/         <- LaTeX papers (manual: reports/papers/README.md)
│   └── quarto/         <- Quarto progress site (Pipeline page in pipeline/)
├── src/<module_name>/  <- Kedro package (pipelines/, settings.py, pipeline_registry.py)
└── tests/
```
