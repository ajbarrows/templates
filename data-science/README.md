# Project Templates

One command creates a fully configured project with the right directory structure, tooling, and git setup.

## Quick Start

```bash
./create my-project --lang python      # Python project (Kedro by default; see config.yaml)
./create my-project --lang python --no-kedro   # Python project without Kedro
./create my-project --lang r           # R project
./create my-project --lang python-r    # Python-primary with R support
./create my-project --lang python --dir /path/to/parent  # override output directory
./create my-project --lang python --no-quarto            # skip Quarto site
```

Run `../install` once to use it from anywhere as `new-project` (a symlink in `~/.local/bin`).

**Prerequisites (system wide):**

- Python 3 for the `create` script. It needs [PyYAML](https://pypi.org/project/PyYAML/); if PyYAML isn't installed, `create` runs itself through `uv` to get it
- [Quarto CLI](https://quarto.org/docs/get-started/)
- `uv` for Python projects; R + `renv` for R/Python+R projects

## Configuration

`config.yaml` controls defaults for all templates:

| Key | Description |
|-----|-------------|
| `default_project_dir` | Where projects are created |
| `default_remote` | Git remote base URL (e.g. `git@github.com:user`) |
| `author.name` | Author name (used in Quarto documents) |
| `author.email` | Author email |
| `python.python_version` | Python version for new projects |
| `python.use_kedro` | `--lang python` uses the Kedro template (override with `--kedro` / `--no-kedro`) |
| `r.use_renv` | Initialise renv on R project creation |
| `python_r.use_renv` | Initialise renv on Python+R project creation |
| `quarto.use_quarto` | Add Quarto website to new projects (default: true) |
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
├── quarto/                 # Quarto website (see below)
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
├── notebooks/              # marimo and Jupyter
├── reports/figures/
├── quarto/                 # Quarto website, plus pipeline/ (Kedro-Viz page)
├── Makefile                # run, viz, viz-build, nb, format, lint, test, render, deploy
└── pyproject.toml
```

It differs from `kedro new` output only where Kedro doesn't care: the `data/` layout matches the
other templates, packaging uses `uv` + hatchling, notebooks use marimo alongside Jupyter, Kedro
telemetry is switched off (`.telemetry`), and the Quarto site, `AGENTS.md` and pre-commit hooks
are added. The files Kedro itself reads are kept exactly as generated (they're
listed in `extend-exclude` in its `pyproject.toml`).

### R (`r-project/`)

R data project with optional `renv` integration.

```
<project>/
├── R/
│   └── load_data.R
├── data/{raw,processed}/
├── models/
├── notebooks/
├── reports/figures/
├── quarto/                 # Quarto website (see below)
├── <project>.Rproj
└── README.md
```

### Python + R (`python-r-project/`)

Python-primary project with R available as a peer environment. Python handles data
processing and modelling; R handles statistical analysis. Data is shared via files
in `data/processed/`. Both languages can be used in the same Quarto document.

```
<project>/
├── <module>/               # Python source package
│   ├── __init__.py
│   └── config.py           # Project paths and logging
├── R/
│   ├── config.R            # R-side paths (mirrors config.py, uses 'here')
│   └── load_data.R
├── tests/
├── data/{raw,interim,processed,external}/
├── models/
├── notebooks/
├── reports/figures/
├── quarto/                 # Quarto website (see below)
├── .Rprofile               # Activates renv automatically
├── Makefile                # format, lint, test, r-restore, clean
└── pyproject.toml
```

### Quarto website (`quarto-site/`)

A Quarto website added automatically to every project under `quarto/`. Figures
saved to `reports/figures/` are accessible from all sections of the site via a
`quarto/figures/` symlink created at project initialisation.

```
quarto/
├── index.qmd               # Home page
├── figures -> ../reports/figures   # Symlink to project figures
├── progress/               # Progress reports (auto-listed)
├── presentations/          # RevealJS talks (auto-listed)
├── papers/                 # Journal articles and preprints (auto-listed)
├── abstracts/              # Conference abstracts (auto-listed)
├── styles.css
└── _quarto.yml             # Site config, navbar, default format
```

To preview: `cd quarto && quarto preview`

#### Scaffolding new content

```bash
cd quarto
./new paper <slug>          # new paper directory
./new presentation <slug>   # new RevealJS talk
./new abstract <slug>       # new conference abstract
./new progress <slug>       # new dated progress update
```

#### Deploying

The site deploys as rendered HTML to an Apache server over SSH. Set `deploy:` in
`config.yaml` (SSH host alias, base path, base URL); each project publishes to
`<base_path>/<project>/`. Per-project settings live in `quarto/_deploy.conf`.

```bash
cd quarto
./deploy --dry-run          # render and preview the changes
./deploy                    # render, check for data files, rsync
```

`make deploy` / `make deploy-dry` do the same from the project root in the Python templates.
In Kedro projects they first export the pipeline graph (`make viz-build`) for the **Pipeline** page.

The safety check refuses to publish data-type files, `collab/`/`converted/` files, marimo output
(`__marimo__/`, HTML exports) and Kedro-Viz exports that include dataset previews.

- **`paper`**
  -
- **`presentation`**
  -
- **`abstract`**
  -

#### Paper export formats

Papers render to multiple output formats automatically, adding an "Other Formats" download panel to the HTML output:

- **HTML** —
- **DOCX** —
- **PDF (Typst)** —

**Todo:** author affiliations aren't going great

To customise DOCX output, add a `reference.docx` to `quarto/papers/` (see the `_metadata.yaml` that `./new paper` creates). To disable exports for a specific version, override `format:` in that version file's frontmatter.



## AI assistants

Projects commit no assistant-specific files. Each gets:

- **`AGENTS.md`**: data rules, structure and commands for any AI coding assistant (Claude Code,
  Codex, Cursor, Copilot and others read it)
- **`AGENTS.local.md.example`**: copy to `AGENTS.local.md` (gitignored) to trust specific locally
  running agents on one machine, e.g. a local model allowed to read `data/`. Dataset restrictions
  in `data/SOURCES.md` (the AI access column) still apply
- **Local assistant files** for each assistant listed under `assistants:` in `config.yaml`, kept
  out of git through `.git/info/exclude`. For Claude Code that's `.claude/settings.local.json`,
  which enforces the data rules with deny rules and the sandbox. See
  [`assistants/README.md`](assistants/README.md)

## Notebooks

The Python templates support marimo and Jupyter side by side in `notebooks/`:

- **marimo** (`make nb`): notebooks are plain `.py` files with no stored outputs, so they're safe
  to commit, diff and lint. `notebooks/explore.py` is a starter. Cached outputs in `__marimo__/`
  are gitignored.
- **Jupyter**: register the kernel (`make register_kernel`, or `make kernel` in Kedro projects).
  Outputs are stripped on commit by nbstripout.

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
   data, the notebook, the Kedro-Viz export (no previews) and, if Quarto is installed, the render.

To upgrade an existing project: bump the same pins, `uv lock --upgrade-package kedro`, apply the
same `kedro-diff` changes, and run the pipeline.

## Standalone Usage

The template init scripts still work independently:

```bash
cd python-project   && ./init.sh my-project
cd r-project        && ./init.sh my-project true
cd python-r-project && ./init.sh my-project true
```

The Kedro template has no standalone script; use `./create`.
