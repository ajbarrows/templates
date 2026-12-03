# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

This repo contains PhD project templates — scaffolding scripts for bootstrapping new research projects. The templates and shared components:

- **kedro-project/** — Kedro project template; the default for `--lang python` (`config.yaml` → `python.use_kedro`)
- **python-project/** — Python data science project template without Kedro (uses `uv` and `hatch`)
- **r-project/** — R data project template; R runs in the container from `r-container/`
- **r-container/** — Rocker-based R container (Docker or Apptainer), added to every R project and to Python projects with `--r`
- **quarto-site/** — Quarto progress-site template (added to all project types as `reports/quarto/`)
- **papers/** — LaTeX paper kit (added to all project types as `reports/papers/`)

These are **templates**, not active projects. Changes here affect the starting point of future projects.

## Unified Create Script

The preferred way to create new projects:

```bash
./create my-project --lang python          # creates in default_project_dir from config.yaml (Kedro by default)
./create my-project --lang python --no-kedro   # plain Python template
./create my-project --lang r               # R project
./create my-project --lang python --r     # Python (Kedro) plus the R container
./create my-project --lang python --dir /tmp  # override target directory
./create my-project --lang python --no-quarto  # skip Quarto progress site
```

`../install` symlinks `create` to `~/.local/bin/new-project` so it runs from any directory. `create` locates the templates via `Path(__file__).resolve()`, so it has to keep working when called through a symlink.

Requires PyYAML. If it isn't importable, `create` re-runs itself via `uv run --no-project --with pyyaml` (guarded by the `CREATE_UV_REEXEC` env var); it exits with an error only if `uv` is missing too.

### `config.yaml` — shared configuration

Controls defaults for both templates: `default_project_dir`, `default_remote` (for git), author info, and language-specific options (Kedro and R-container defaults for Python, the Rocker base image for R). Edit this file to customize your setup.

### What it does

1. Copies the language template to `<target_dir>/<name>/` (`kedro-project/` for `--lang python` unless `--no-kedro`)
2. Runs language-specific initialization (module rename + `uv sync` for Python; placeholder substitution for R)
3. For R projects, and Python projects with `--r`: copies `r-container/` → `container/` (plus `r-project/R/` into Python projects), sets the base image from `config.yaml` → `r.base_image`, and inserts `r-container/SECTION.md` into `AGENTS.md` and `README.md`
4. Copies `quarto-site/` → `<target_dir>/<name>/reports/quarto/` (merging into the Kedro template's `reports/quarto/pipeline/`) and substitutes `project_name`, `author_name`, and `project_github_url` tokens throughout; for Kedro projects it uncomments the Pipeline navbar entry
5. Copies `papers/` → `<target_dir>/<name>/reports/papers/` (every project type, not optional)
6. Initializes a git repo and sets remote from config

The standalone script `python-project/init.sh` still works independently.

## Python Template

### Key Commands (all via `uv run` through Makefile)

```bash
make format    # ruff format + ruff check --fix
make lint      # ruff check
make test      # pytest
make clean     # remove __pycache__, .ruff_cache, .pytest_cache, etc.
```

### Initialization

`./init.sh <project-name>` renames the `project_name/` package, updates references in `pyproject.toml` and `tests/`, then runs `uv sync`.

### Architecture

- `project_name/config.py` — Central config: project paths (PROJ_ROOT, DATA_DIR, etc.) and loguru logger re-export. All path constants derive from `PROJ_ROOT`.
- `pyproject.toml` — Hatchling build, ruff config (line-length 99, py311+, E/F/I/W rules), pytest config.
- Data directory convention: `data/{raw,interim,processed,external}` — raw is immutable.

## Kedro Template

`kedro-project/` is a Kedro 1.x project (`kedro new --tools test,data`) adapted to this repo:

- **Kedro-owned files, kept exactly as generated:** `src/project_name/{__init__,__main__,settings,pipeline_registry}.py`, `src/project_name/pipelines/__init__.py`, `tests/test_run.py`, `tests/pipelines/__init__.py`, `conf/README.md`. They're excluded from ruff (`extend-exclude`) so they stay verbatim and `kedro-diff` output applies cleanly. `catalog.yml` keeps Kedro's header plus commented examples.
- **Changed from `kedro new`:** `data/{raw,interim,processed,external}` instead of `01_raw…08_reporting`; hatchling + `[dependency-groups]` instead of setuptools + `requirements.txt`; ruff settings match the other templates; ipykernel and nbstripout in the dev group (notebooks are edited in VS Code); Kedro's `.gitignore` rules merged into the template's; no `conf/logging.yml`.
- **Added:** `AGENTS.md`, `AGENTS.local.md.example`, pre-commit, `Makefile`, `reports/quarto/pipeline/index.qmd` (embeds the Kedro-Viz export from `make viz-build`).
- `create` substitutions: `[project] name` and `[tool.kedro] project_name` get the project name; `package_name`, `src/project_name`, isort and `AGENTS.md` get the module name.

Maintenance scripts (data-science root):
- `./kedro-diff [<old>] <new>` — diffs `kedro new` output between two Kedro versions (default old: the template's `kedro_init_version`)
- `./check-kedro [--keep]` — creates a scratch Kedro project and checks tests, lint, `kedro run` on synthetic data, the `kedro.ipython` extension, the Kedro-Viz export, the Quarto render and a page export, and a paper (two rounds, a diff, numbers from a Kedro node)

The upgrade procedure is in `README.md` → "Updating Kedro". Run commands with `KEDRO_DISABLE_TELEMETRY=1` outside a project (e.g. `uvx kedro new`); inside a project Kedro asks for consent on first run and stores it in the gitignored `.telemetry`.

## AI Assistant Files

Projects stay LLM-agnostic: nothing assistant-specific is committed to a new project. This repo may reference Claude freely.

- Each project template has `AGENTS.md` (data rules, structure, commands — no tool names) and `AGENTS.local.md.example`. `AGENTS.local.md` is gitignored; it lets a user trust named, locally running agents on one machine.
- `assistants/<name>/` holds per-assistant files; `create`'s `ASSISTANT_FILES` maps them to project paths, and `setup_assistants` copies them for each name in `config.yaml` → `assistants` and lists them in `.git/info/exclude`.
- Claude: `assistants/claude/settings.local.json` → `.claude/settings.local.json` with `Read(...)` deny rules for `data/`, `conf/local/`, notebook outputs and data extensions, plus `sandbox.enabled` so the same paths are blocked for scripts. No `CLAUDE.md` is created: Claude Code reads `AGENTS.md` natively, and a `CLAUDE.md`/`CLAUDE.local.md` would stop that. `.claudeignore` has no effect in Claude Code, so templates don't ship it.
- When adding a protected path or data extension, update the template `AGENTS.md` files and `assistants/claude/settings.local.json`.

## Notebooks

Python templates use Jupyter notebooks edited in VS Code: `ipykernel` and `nbstripout` in the dev group (no JupyterLab), nbstripout strips outputs on commit, and `notebooks/*.ipynb` is denied in the Claude settings. `notebooks/` ships empty. Kedro projects use Kedro's Jupyter integration: `make kernel` runs `kedro jupyter setup` (a `kedro_<package>` kernel, shown in VS Code as "Kedro (<package>)", that loads `kedro.ipython`).

## R Template

`r-project/` is copied directly. There's no `.Rproj`, `renv` or host R: all R code runs in the container.

- `R/config.R` — path constants via `here::here()`; `R/load_data.R` — data loading entry point
- `data/{raw,interim,processed,external}/`, `reports/figures/`, `models/`, `notebooks/` — tracked via `.gitkeep`
- `AGENTS.md` and `README.md` hold an `R_SECTION` line that `create` replaces with `r-container/SECTION.md`

## R Container

All R code runs in a container built from a Rocker image, never with a locally installed R. `r-container/` becomes the project's `container/`:

- `Dockerfile` and `apptainer.def` — same base image (`ROCKER_IMAGE`, substituted from `config.yaml` → `r.base_image`); both run `install.sh`, so there's one list of dependencies
- `install.sh` — system libraries (apt) and an optional Quarto install; then runs `packages.R`
- `packages.R` — R packages; fails the build if any didn't install. Versioned Rocker images install from a dated Posit Package Manager snapshot, so the image tag pins package versions (no `renv`)
- `run` — `container/run [cmd...]` (default `R`; `--build` to rebuild). Engine: `R_CONTAINER_ENGINE`, else Apptainer if installed, else Docker. Images are tagged (Docker) or named (`r-<hash>.sif`, gitignored) by a checksum of the build files, so they rebuild automatically when those change, and older ones are removed. The project is mounted at its own path so paths and `here::here()` match the host; Docker runs as the calling user, Apptainer with `--cleanenv --no-home` so host R libraries don't leak in
- `create` substitutes the image name (`<project>-r`) in `run`

Python projects with `--r` (default `config.yaml` → `python.with_r`) get `container/`, `R/` and a `.Renviron` gitignore entry. Python and R exchange data through files in `data/processed/`.

## Quarto Template

`quarto-site/` is copied into every new project as `reports/quarto/`. It is a Quarto website used only for progress updates:

- **progress/** — dated `.qmd` progress updates (`progress/<YYYY-MM-DD>-<slug>.qmd`); listed automatically in the sidebar
- **pipeline/** — Kedro projects only: shipped by `kedro-project/reports/quarto/pipeline/`, embeds the Kedro-Viz export

Papers live in `reports/papers/` (below), not in the Quarto site.

`create` symlinks `reports/quarto/figures` → `../figures` so progress updates can use `../figures/<name>.png`.

### Placeholder tokens (substituted by `create`)

| Token | Source |
|---|---|
| `project_name` | CLI `name` argument |
| `author_name` | `config.yaml` → `author.name` |
| `project_github_url` | `config.yaml` → `default_remote/name` |

### Key files

- `_quarto.yml` — site config, navbar, format defaults; holds the project-wide `author:` default (top-level key, applied to all documents)
- `styles.css` — minimal custom CSS
- `new` — `./new <slug>` scaffolds a dated progress update. The template ships with no example content; `new` is the single source of starter files.
- `export.py` — exports one page as a standalone, self-contained HTML file to `reports/exports/` (gitignored in every template; `make export PAGE=...` in Python templates). It renders a copy of the page in a temporary symlink mirror of the project with no `_quarto.yml`, merging the site's `format.html` and `author` into the page's front matter. It's a uv script with PEP 723 inline metadata (PyYAML), so it doesn't depend on the project's environment; it sets `QUARTO_PYTHON` to `.venv/bin/python` only if that exists. It derives the project root as `reports/quarto/../..`, so the site must stay at `reports/quarto/`. It contains no placeholder tokens (`create` only substitutes `.qmd/.yml/.css` files anyway).

To preview: `make preview` from the project root (Python/Kedro), or `quarto preview reports/quarto`.

## Papers (`papers/`)

Copied into every project as `reports/papers/`. The user's workflow: one paper per folder, text in `sections/`, one wrapper per journal in `venues/`, and every version sent to co-authors frozen as a numbered round. A round is the unit of versioning: several rounds go out per venue, and a submission is a round with a label.

- `paper` — the CLI (stdlib Python, must run on macOS's system Python 3.9: keep `from __future__ import annotations`, no `match`, no 3.10+ APIs). Subcommands `new`, `build`, `watch`, `round`, `diff`, `rounds`. It derives the project root as `reports/papers/../..`. `round` builds, reads latexmk's `.fls` to find every project-local input, copies figures/tables/styles into `rounds/vNN-<venue>[-<label>]/source/` (named relative to the search directory they came from), flattens with `latexpand` twice (pass 1 from the paper directory: sections and `.bbl`; pass 2 inside `source/`: tables and numbers, which latexpand can't find through `TEXINPUTS`), compiles `paper.pdf` from `source/` with TeX search variables cleared, runs latexdiff against the previous round with number macros expanded in the body (so changed numbers are marked), lists changed figures (PDF timestamps and IDs ignored), writes `ROUND.md`, converts the source to `paper.docx` with pandoc (numbers expanded, BibTeX's inlined bibliography stripped, `--citeproc` with the source's or paper's `.bib`, a paper-level `.csl` if present), writes `ROUND.md` (including an **Analysis code** line: the project repo's `git log -1`, else `reports/CODE_VERSION`), then commits only the paper's folder, running git in the paper's folder so papers can live in their own repository nested in the project, and tags `paper/<slug>/vNN`. Search folders come from parsing `latexmkrc`'s `ensure_path(...)` calls (TEXINPUTS roots name the frozen copies; BIBINPUTS is passed to biber). Every round's `source/references.bib` holds only the cited entries: biblatex via `biber --output-format=bibtex` on the `.bcf`, with `\bibliography`/`\addbibresource` in the frozen `main.tex` repointed to it (if the class names the files itself, the original names are kept); BibTeX by copying the `.aux` citations' entries, plus `@string`s and crossref parents, out of the `\bibdata` files. A `.bib` outside the paper needs both `ensure_path('BIBINPUTS', ...)` (biber/bibtex) and `push @BIBINPUTS, ...` (latexmk's own existence check, which otherwise vetoes biber silently).
- `README.md` — the user-facing manual; keep it in step with the CLI and `_template/`.
- `_template/` — copied by `paper new`: `Makefile` (`VENUE`, targets wrapping `paper`), `latexmkrc` (search paths `styles`, `../../figures`, `../../tables`; `$out_dir = 'build'`; `$recorder = 1`, which `round` needs; SyncTeX), `venues/article.tex` (`AUTHOR_NAME` filled from `git config user.name`), `sections/`, `refs.bib`, `styles/`, `.gitignore`.
- Numbers helpers: `python-project/project_name/latex.py`, `kedro-project/src/project_name/latex.py` (same module), `r-project/R/latex.R`. Names letters only; ints get `{,}` separators; other numbers must be pre-formatted strings.
- Template support: `reports/tables/.gitkeep` in every template, `TABLES_DIR` in `config.py`/`config.R`, `make new-paper` in the Python Makefiles, `text-textdataset` extra in the Kedro template, and `reports/papers/*/rounds/` excluded from `check-added-large-files` in every `.pre-commit-config.yaml`.

## Style

- Python: ruff with `line-length = 99`, `target-version = "py311"`, lint rules `E, F, I, W`
- Python package manager: `uv` (not pip)
