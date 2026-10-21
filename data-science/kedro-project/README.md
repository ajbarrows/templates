# project_name

A [Kedro](https://docs.kedro.org) project. Datasets are declared in `conf/base/catalog.yml`,
processing steps are plain Python functions wired into pipelines under `src/project_name/pipelines/`,
and results are published through the Quarto site in `quarto/`.

## Setup

```bash
uv sync         # install dependencies into .venv
make kernel     # register a Jupyter kernel (for Jupyter and Quarto)
```

## Usage

```bash
make help       # show all commands
make run        # run the default pipeline (uv run kedro run)
make viz        # explore the pipeline graph locally
make nb         # open marimo notebooks
make test       # run tests
make format     # format code with ruff
make render     # export the pipeline graph and render the Quarto site
make deploy     # ...and publish it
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

marimo and Jupyter notebooks both live in `notebooks/`.

- **marimo** (`make nb`): notebooks are plain `.py` files with no stored outputs.
  `notebooks/explore.py` shows how to load the catalog; `catalog.load("<name>")` loads a dataset.
- **Jupyter**: select the kernel registered by `make kernel`, then run `%load_ext kedro.ipython`
  in the first cell to get `catalog`, `context`, `session` and `pipelines`. Outputs are stripped on
  commit by nbstripout.

When code in a notebook settles, move it into a pipeline's `nodes.py`.

### Pipeline page on the Quarto site

`make viz-build` exports the pipeline graph with `kedro viz build` into `quarto/pipeline/viz/`,
which the site's **Pipeline** page shows. `make render` and `make deploy` run it first. The export
holds the pipeline's structure, node source code and parameter values, but no data; `quarto/deploy`
refuses to publish it if dataset previews have been included.

## Data security

- `data/`, `conf/local/` (credentials), `.viz/` and `__marimo__/` (cached notebook outputs) are
  gitignored
- Classify every dataset in `data/SOURCES.md`, including which AI tools may process it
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
├── notebooks/          <- marimo and Jupyter notebooks
├── quarto/             <- Quarto website (Pipeline page in quarto/pipeline/)
├── reports/
│   └── figures/        <- Generated figures
├── src/<module_name>/  <- Kedro package (pipelines/, settings.py, pipeline_registry.py)
└── tests/
```
