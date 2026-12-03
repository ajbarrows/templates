# Project Templates

One command creates a fully configured project with the right directory structure, tooling, and git setup.

## Quick Start

```bash
./create my-project --lang python      # Python project (Kedro by default; see config.yaml)
./create my-project --lang python --no-kedro   # Python project without Kedro
./create my-project --lang r           # R project
./create my-project --lang python --r  # Python project plus the R container
./create my-project --lang python --dir /path/to/parent  # override output directory
./create my-project --lang python --no-quarto            # skip Quarto progress site
```

Run `../install` once to use it from anywhere as `new-project` (a symlink in `~/.local/bin`).

**Prerequisites (system wide):**

- Python 3 for the `create` script. It needs [PyYAML](https://pypi.org/project/PyYAML/); if PyYAML isn't installed, `create` runs itself through `uv` to get it
- [Quarto CLI](https://quarto.org/docs/get-started/)
- `uv` for Python projects; Docker or Apptainer to run R (no local R install needed)

## Configuration

`config.yaml` controls defaults for all templates:

| Key | Description |
|-----|-------------|
| `default_project_dir` | Where projects are created |
| `default_remote` | Git remote base URL (e.g. `git@github.com:user`) |
| `author.name` | Author name (used in Quarto documents) |
| `author.email` | Author email |
| `python.use_kedro` | `--lang python` uses the Kedro template (override with `--kedro` / `--no-kedro`) |
| `python.with_r` | Add the R container to Python projects (override with `--r` / `--no-r`) |
| `r.base_image` | Rocker image the R container is built from (e.g. `rocker/r-ver:4.6.2`) |
| `quarto.use_quarto` | Add the Quarto progress site (`reports/quarto/`) to new projects (default: true) |
| `assistants` | AI assistants whose local, uncommitted project files `create` installs (e.g. `claude`) |


## Templates

### Python (`python-project/`)

Data science project using `uv`, `hatch`, `ruff`, and `pytest`.

```
<project>/
├── <module>/               # Source package
│   ├── __init__.py
│   └── config.py           # Project paths and logging
├── tests/
├── data/{raw,interim,processed,external}/
├── models/
├── notebooks/
├── reports/figures/
├── reports/tables/         # Generated LaTeX tables and numbers.tex
├── reports/papers/         # LaTeX papers (see below)
├── reports/quarto/         # Quarto progress site (see below)
├── Makefile                # format, lint, test, clean
└── pyproject.toml
```

### Kedro (`kedro-project/`)

The default for `--lang python`. A [Kedro](https://docs.kedro.org) project: datasets are declared
in `conf/base/catalog.yml`, processing steps are plain functions wired into pipelines, and the
pipeline graph is published on the Quarto site's **Pipeline** page (a static Kedro-Viz export).

```
<project>/
├── conf/base/              # catalog.yml, parameters*.yml
├── conf/local/             # credentials (gitignored)
├── src/<module>/           # pipelines/, settings.py, pipeline_registry.py
├── tests/
├── data/{raw,interim,processed,external}/
├── models/
├── notebooks/              # Jupyter (Kedro kernel)
├── reports/figures/
├── reports/tables/         # Generated LaTeX tables and numbers.tex
├── reports/papers/         # LaTeX papers (see below)
├── reports/quarto/         # Quarto progress site, plus pipeline/ (Kedro-Viz page)
├── Makefile                # run, viz, viz-build, kernel, format, lint, test, render
└── pyproject.toml
```

It differs from `kedro new` output only where Kedro doesn't care: the `data/` layout matches the
other templates, packaging uses `uv` + hatchling, notebooks use Kedro's Jupyter kernel, and the Quarto progress site, `AGENTS.md` and pre-commit hooks
are added. The files Kedro itself reads are kept exactly as generated (they're
listed in `extend-exclude` in its `pyproject.toml`).

### R (`r-project/`)

R data project. R runs in the project's container (below), not a local R install.

```
<project>/
├── R/
│   ├── config.R            # Project paths (uses 'here')
│   └── load_data.R
├── container/              # R container (see below)
├── data/{raw,interim,processed,external}/
├── models/
├── notebooks/
├── reports/figures/
├── reports/tables/         # Generated LaTeX tables and numbers.tex
├── reports/papers/         # LaTeX papers (see below)
├── reports/quarto/         # Quarto progress site (see below)
└── README.md
```

### R container (`r-container/`)

All R code runs in a container built from a [Rocker](https://rocker-project.org) image, with
Docker on a laptop or Apptainer on HPC. Every R project gets it as `container/`; Python projects
get it (plus `R/`) with `--r`. Python and R share data through files in `data/processed/`.

```
container/
├── Dockerfile              # FROM <r.base_image>; runs install.sh
├── apptainer.def           # Same base image and install.sh, for Apptainer
├── install.sh              # System libraries (apt), optional Quarto
├── packages.R              # R packages
└── run                     # container/run [command...]
```

```bash
container/run Rscript R/load_data.R   # run a script
container/run                         # interactive R
container/run --build                 # rebuild the image
R_CONTAINER_ENGINE=docker container/run ...   # default: apptainer if installed, else docker
```

The image is rebuilt automatically when any build file changes. Package versions are pinned by
the Rocker image tag (versioned images install from a dated Posit Package Manager snapshot), so
there's no `renv`. To render Quarto documents with R chunks, uncomment the Quarto install in
`install.sh` and run `container/run quarto render reports/quarto/`.

### Quarto progress site (`quarto-site/`)

Every project gets a Quarto website under `reports/quarto/`, used only for progress updates.
Figures saved to `reports/figures/` are available to it through a `reports/quarto/figures/`
symlink created at project initialisation.

```
reports/
├── figures/                # Generated figures
└── quarto/
    ├── index.qmd           # Home page
    ├── figures -> ../figures   # Symlink to project figures
    ├── progress/           # Dated progress updates (auto-listed in the sidebar)
    ├── pipeline/           # Kedro projects only: Kedro-Viz export page
    ├── new                 # Scaffolds a progress update
    ├── export.py           # Exports one page as a standalone HTML file
    ├── styles.css
    └── _quarto.yml         # Site config, navbar, default format
```

To preview: `make preview` (Python), or `quarto preview reports/quarto` (R).

To add a progress update:

```bash
cd reports/quarto
./new <slug>                # creates progress/<YYYY-MM-DD>-<slug>.qmd
```

To share one page on its own (e.g. by email), export it as a single self-contained HTML file
without the site's navbar and sidebar, keeping its theme, CSS and author:

```bash
make export PAGE=progress/<file>.qmd             # Python projects
reports/quarto/export.py progress/<file>.qmd     # any project; -o <file>.html to choose the output
```

The export goes to `reports/exports/<file>.html` (gitignored). It runs as a uv script (PyYAML from
inline metadata) and uses the project's `.venv` for Python cells when there is one. Links to other
pages of the site don't work in an export, and pages with R chunks need R and Quarto on the host
(the export doesn't run inside the R container).

### LaTeX papers (`papers/`)

Every project gets `reports/papers/`: a stdlib-Python `paper` command, its manual
([`papers/README.md`](papers/README.md), copied into each project) and `_template/`, the starting
point for each paper. A paper keeps its text in `sections/` and one wrapper per journal in
`venues/`. Figures and tables are read in place from `reports/figures/` and `reports/tables/`
through `latexmkrc` search paths, so no symlinks are needed. Every version sent to co-authors is
frozen as a numbered *round*: the PDF, a latexdiff against the previous round, and a flattened,
self-contained source. Each round is committed and tagged.

```bash
make new-paper NAME=aim1-main        # Python projects; any project: reports/papers/paper new aim1-main
cd reports/papers/aim1-main
make                                 # draft: build/<venue>.pdf
make round                           # freeze, diff, commit and tag the next round
make diff FROM=v03                   # changes since round 3
```

Numbers quoted in the text come from the pipeline as LaTeX macros in `reports/tables/numbers.tex`,
written by `latex_macros` / `write_latex_macros` (`<module>/latex.py`, Kedro's
`src/<module>/latex.py`) or `write_latex_macros()` (`R/latex.R`). Rounds need `latexmk`,
`latexpand` and `latexdiff` (TeX Live / MacTeX). To change the paper skeleton for future
projects, edit `papers/_template/`.

## AI assistants

Projects commit no assistant-specific files. Each gets:

- **`AGENTS.md`**: data rules, structure and commands for any AI coding assistant (Claude Code,
  Codex, Cursor, Copilot and others read it)
- **`AGENTS.local.md.example`**: copy to `AGENTS.local.md` (gitignored) to trust specific locally
  running agents on one machine, e.g. a local model allowed to read `data/`. Data-use agreements
  still apply
- **Local assistant files** for each assistant listed under `assistants:` in `config.yaml`, kept
  out of git through `.git/info/exclude`. For Claude Code that's `.claude/settings.local.json`,
  which enforces the data rules with deny rules and the sandbox. See
  [`assistants/README.md`](assistants/README.md)

## Notebooks

The Python templates use Jupyter notebooks, edited in VS Code. Select the project's `.venv`
as the kernel. Outputs are stripped on commit by nbstripout.

In Kedro projects, `make kernel` runs `kedro jupyter setup`, which registers a `kedro_<package>`
kernel that loads `kedro.ipython`: notebooks start with `catalog`, `context`, `session` and
`pipelines` defined. In VS Code, pick it with **Select Kernel → Jupyter Kernel… → Kedro (<package>)**.

## Updating Kedro

Each project pins its Kedro version, so updating the template never affects existing projects.

1. Read Kedro's [release notes](https://github.com/kedro-org/kedro/blob/main/RELEASE.md)
   (and the migration guide for a major version).
2. `./kedro-diff <new-version>` shows what changed in Kedro's own `kedro new` output since the
   template's version. Apply changes to the Kedro-owned files in `kedro-project/`; for
   `pyproject.toml` copy only `[tool.kedro]` keys and dependency floors; merge new `.gitignore`
   entries (and add them to `assistants/claude/settings.local.json` if they could hold data). Ignore changes to the
   `data/0x_*` folders, `requirements.txt` and Jupyter dependencies.
3. Bump `kedro`, `kedro_init_version`, `kedro-datasets` and `kedro-viz` in
   `kedro-project/pyproject.toml`.
4. `./check-kedro` creates a throwaway project and checks tests, lint, a `kedro run` on synthetic
   data, the `kedro.ipython` extension, the Kedro-Viz export (no previews), if Quarto is installed the render, and if TeX Live is
   installed a paper with two rounds whose numbers come from a Kedro node.

To upgrade an existing project: bump the same pins, `uv lock --upgrade-package kedro`, apply the
same `kedro-diff` changes, and run the pipeline.

## Standalone Usage

The template init scripts still work independently:

```bash
cd python-project && ./init.sh my-project
```

The Kedro and R templates have no standalone script; use `./create`.
