# project_name

## Setup

```bash
./init.sh <project-name>
```

## Usage

```bash
make help       # show available commands
make format     # format code with ruff
make lint       # check for lint errors
make test       # run tests with pytest
make clean      # remove build artifacts
make preview    # preview the Quarto progress site
make export PAGE=progress/<file>.qmd   # one page as a standalone HTML file in reports/exports/
make new-paper NAME=<slug>             # start a LaTeX paper (manual: reports/papers/README.md)
```

## Project Structure

```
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
│   └── quarto/         <- Quarto progress site
├── <module_name>/      <- Source code package
│   ├── __init__.py
│   └── config.py       <- Project paths and logging
└── tests/              <- Test suite
```

## AI assistants

`AGENTS.md` gives AI coding assistants the project's data rules. To trust a locally running agent
on this machine, copy `AGENTS.local.md.example` to `AGENTS.local.md` (gitignored) and name it there.
