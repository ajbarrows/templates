# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

This repo contains PhD project templates — scaffolding scripts for bootstrapping new research projects. There are four project templates:

- **kedro-project/** — Kedro project template; the default for `--lang python` (`config.yaml` → `python.use_kedro`)
- **python-project/** — Python data science project template without Kedro (uses `uv` and `hatch`)
- **r-project/** — R data project template (uses `renv`, optionally `targets`)
- **python-r-project/** — Python-primary project with R support (uses `uv` + `renv`, side-by-side)
- **quarto-site/** — Quarto website template (added automatically to all project types)

These are **templates**, not active projects. Changes here affect the starting point of future projects.

## Unified Create Script

The preferred way to create new projects:

```bash
./create my-project --lang python          # creates in default_project_dir from config.yaml (Kedro by default)
./create my-project --lang python --no-kedro   # plain Python template
./create my-project --lang r               # R project
./create my-project --lang python-r        # Python-primary with R support
./create my-project --lang python --dir /tmp  # override target directory
./create my-project --lang python --no-quarto  # skip Quarto site
```

`../install` symlinks `create` to `~/.local/bin/new-project` so it runs from any directory. `create` locates the templates via `Path(__file__).resolve()`, so it has to keep working when called through a symlink.

Requires PyYAML. If it isn't importable, `create` re-runs itself via `uv run --no-project --with pyyaml` (guarded by the `CREATE_UV_REEXEC` env var); it exits with an error only if `uv` is missing too.

### `config.yaml` — shared configuration

Controls defaults for both templates: `default_project_dir`, `default_remote` (for git), author info, and language-specific options (Python version, renv/targets for R). Edit this file to customize your setup.

### What it does

1. Copies the language template to `<target_dir>/<name>/` (`kedro-project/` for `--lang python` unless `--no-kedro`)
2. Runs language-specific initialization (module rename + `uv sync` for Python; `.Rproj` rename + optional `renv::init()` for R)
3. Copies `quarto-site/` → `<target_dir>/<name>/quarto/` (merging into the Kedro template's `quarto/pipeline/`) and substitutes `project_name`, `author_name`, and `project_github_url` tokens throughout; for Kedro projects it uncomments the Pipeline navbar entry
4. Initializes a git repo and sets remote from config

The standalone scripts (`python-project/init.sh`, `r-project/init.sh`) still work independently.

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
- **Changed from `kedro new`:** `data/{raw,interim,processed,external}` instead of `01_raw…08_reporting`; hatchling + `[dependency-groups]` instead of setuptools + `requirements.txt`; ruff settings match the other templates; marimo + ipykernel instead of jupyterlab; Kedro's `.gitignore` rules merged into the template's; no `conf/logging.yml`.
- **Added:** `AGENTS.md`, `AGENTS.local.md.example`, pre-commit, `data/SOURCES.md`, `Makefile`, `notebooks/explore.py`, `quarto/pipeline/index.qmd` (embeds the Kedro-Viz export from `make viz-build`).
- `create` substitutions: `[project] name` and `[tool.kedro] project_name` get the project name; `package_name`, `src/project_name`, isort and `AGENTS.md` get the module name.

Maintenance scripts (data-science root):
- `./kedro-diff [<old>] <new>` — diffs `kedro new` output between two Kedro versions (default old: the template's `kedro_init_version`)
- `./check-kedro [--keep]` — creates a scratch Kedro project and checks tests, lint, `kedro run` on synthetic data, the notebook, the Kedro-Viz export and the Quarto render

The upgrade procedure is in `README.md` → "Updating Kedro". Run commands with `KEDRO_DISABLE_TELEMETRY=1` outside a project (e.g. `uvx kedro new`); inside a project Kedro asks for consent on first run and stores it in the gitignored `.telemetry`.

## AI Assistant Files

Projects stay LLM-agnostic: nothing assistant-specific is committed to a new project. This repo may reference Claude freely.

- Each project template has `AGENTS.md` (data rules, structure, commands — no tool names) and `AGENTS.local.md.example`. `AGENTS.local.md` is gitignored; it lets a user trust named, locally running agents on one machine. `data/SOURCES.md` has an AI access column (`none` / `local` / `any`) that limits even trusted agents.
- `assistants/<name>/` holds per-assistant files; `create`'s `ASSISTANT_FILES` maps them to project paths, and `setup_assistants` copies them for each name in `config.yaml` → `assistants` and lists them in `.git/info/exclude`.
- Claude: `assistants/claude/settings.local.json` → `.claude/settings.local.json` with `Read(...)` deny rules for `data/`, `conf/local/`, notebook outputs and data extensions, plus `sandbox.enabled` so the same paths are blocked for scripts. No `CLAUDE.md` is created: Claude Code reads `AGENTS.md` natively, and a `CLAUDE.md`/`CLAUDE.local.md` would stop that. `.claudeignore` has no effect in Claude Code, so templates don't ship it.
- When adding a protected path or data extension, update the template `AGENTS.md` files, `assistants/claude/settings.local.json` and `BLOCKED_EXT` in `quarto-site/deploy`.

## Notebooks

All Python templates ship marimo and Jupyter side by side: `marimo` and `ipykernel` in the dev group, `make nb` / `make nb-check`, `notebooks/explore.py` starter (`project_name` substituted by `create`), `__marimo__/` gitignored (and denied in the Claude settings), nbstripout for `.ipynb`.

## R Template

The r-project/ directory contains the visible file structure that is copied directly (like the Python template):

- `project_name.Rproj` — placeholder renamed to `{project_name}.Rproj` on init
- `R/load_data.R` — data loading entry point
- `data/{raw,processed}/`, `reports/figures/`, `models/`, `notebooks/` — tracked via `.gitkeep`
- `.gitignore` — R-appropriate ignores (history, session data, renv, data/models)
- `README.md` — `project_name` placeholder substituted on init

### Initialization

`./init.sh <project-name> [use_renv]` renames `project_name.Rproj`, updates the README, and optionally runs `renv::init()`.

## Python+R Template

`python-r-project/` is a Python-primary project with R available as a peer environment.

- Python: `uv`, `hatch`, `pyproject.toml`, same package/config/test structure as the Python template
- R: `R/config.R` mirrors `config.py` path constants using the `here` package; `R/load_data.R` is the data entry point; `.Rprofile` activates `renv` automatically
- Makefile: same Python targets plus `make r-restore` for `renv::restore()`
- `.gitignore`: combined Python + R ignores; `renv/library/` excluded, `renv.lock` tracked
- `config.yaml` → `python_r.use_renv` controls whether `renv::init()` runs on creation

Workflow: Python processes data → saves to `data/processed/` → R reads for statistical analysis → figures saved to `reports/figures/` → Quarto picks them up via `quarto/figures/` symlink.

## Quarto Template

`quarto-site/` is copied into every new project as `quarto/`. It is a Quarto website with three sections:

- **progress/** — Listing of `.qmd` progress reports; add new files and they appear automatically
- **presentations/** — Grid listing of RevealJS talks; each talk lives in `presentations/<slug>/index.qmd` with `format: revealjs`
- **papers/** — Two-level listing of journal articles and preprints:
  - `papers/index.qmd` → one row per paper (reads `*/index.qmd`)
  - `papers/<slug>/index.qmd` → paper overview page; embeds a sub-listing of version files in the same directory
  - `papers/<slug>/<version>.qmd` → individual version files (any name, e.g. `v1-draft.qmd`, `v2-submitted.qmd`); title may change between versions; categories encode both version tag (`v1`, `v2`) and status (`draft`, `submitted`, …)
- **abstracts/** — Table listing of conference abstracts; each entry lives in `abstracts/<slug>/index.qmd`

### Placeholder tokens (substituted by `create`)

| Token | Source |
|---|---|
| `project_name` | CLI `name` argument |
| `author_name` | `config.yaml` → `author.name` |
| `project_github_url` | `config.yaml` → `default_remote/name` |

### Key files

- `_quarto.yml` — site config, navbar, format defaults; holds the project-wide `author:` default (top-level key, applied to all documents) and commented collaborator profile blocks for copy-paste
- `styles.css` — minimal custom CSS
- `new` — scaffolds content: `./new paper|presentation|abstract|progress <slug>`. The template ships with no example content; `new` is the single source of starter files.
- `deploy` — renders the site and rsyncs `_site/` over SSH to the Apache server (see below)
- `_deploy.conf` — per-project deploy settings (`PROJECT`, `SSH_HOST`, `REMOTE_DIR`, `SITE_URL`), written by `create` from `config.yaml` → `deploy:`

### Author metadata

Two-level default system — no `author:` field needed in individual version files:

- **`_quarto.yml` top-level `author:`** — project-wide default; applies to every document that doesn't override it. Covers solo papers automatically.
- **`papers/<slug>/_metadata.yaml`** — paper-specific author list; overrides the global default for every version file in that directory. Create this file when a paper has co-authors.

Collaborator profile blocks are kept as comments in `_quarto.yml` for copy-paste into a paper's `_metadata.yaml`. When the author list changes between versions (rare), override `author:` in that specific version file's frontmatter.

To preview: `cd quarto && quarto preview`

### Collaborator DOCX workflow

`papers/collab` is a script for the send-DOCX-get-tracked-changes review cycle:

```bash
# 1. Render a version to DOCX and save as the baseline
papers/collab export my-paper v1-draft

# 2. Send papers/my-paper/collab/baseline.docx to collaborators.
#    When they return it with tracked changes, save as:
#    papers/my-paper/collab/returned.docx

# 3. Review changes (word-diff + annotated _review.md)
papers/collab review my-paper
```

The `review` command produces:
- A word-diff printed to the terminal (git word-diff or plain diff)
- `collab/_review.md` — full annotated version with `[text]{.insertion}` / `[text]{.deletion}` markup

Apply desired changes manually to the `.qmd` source; the `.qmd` is always the source of truth.
The `collab/` directory under each paper holds `baseline.docx` and `returned.docx` as artifacts.
Generated `_*.md` files are gitignored.

### Format conversion with Zotero live citations

`papers/convert` converts between QMD, DOCX, and LaTeX formats:

```bash
# QMD → DOCX with Zotero live citation fields (Zotero must be open)
papers/convert to-docx my-paper v1-draft

# QMD → LaTeX with citeproc-rendered references (self-contained, e.g. arXiv)
papers/convert to-latex my-paper v1-draft

# QMD → LaTeX with raw \cite{} commands + .bib copy (for journal submission)
papers/convert to-latex my-paper v1-draft --raw-bib

# DOCX → QMD (citations become formatted text; manual cleanup needed)
papers/convert to-qmd my-paper collab/baseline.docx
```

Output lands in `papers/<slug>/converted/`.

**BBT filter setup** (required for `to-docx`):
1. Install Zotero + [Better BibTeX](https://retorque.re/zotero-better-bibtex/)
2. Download the filter: `curl -L https://github.com/retorquere/zotero-better-bibtex/releases/latest/download/zotero.lua --create-dirs -o ~/.pandoc/filters/zotero.lua`
3. Keep Zotero open when running `to-docx` — the filter calls Zotero's HTTP API to resolve citekeys into live fields

Set `ZOTERO_BBT_FILTER=/path/to/zotero.lua` to override the auto-detected location.

The `.qmd` is always the source of truth; `converted/` holds disposable output artifacts.

### Deployment

The site always deploys as pre-rendered HTML to an Apache server. Rendering happens locally because code chunks read `data/`, which never leaves the machine — so no CI.

```bash
cd quarto && ./deploy            # render, safety check, rsync
./deploy --dry-run               # show what would change on the server
./deploy --no-render             # ship the existing _site/
make deploy / make deploy-dry    # same, from the project root (Python templates)
```

- Each project deploys to `<base_path>/<project>/`, served at `<base_url>/<project>/` (`config.yaml` → `deploy:`); `create` writes these into `quarto/_deploy.conf` and sets `website.site-url`
- The safety check aborts if `_site/` contains data-type files (`BLOCKED_EXT`), anything under `collab/`, `converted/` or `__marimo__/`, a marimo HTML export, a Kedro-Viz export with dataset previews, or a file over 50 MB
- `rsync --delete` mirrors `_site/` exactly; the script refuses to run unless `REMOTE_DIR` is absolute and ends in `/<PROJECT>`
- `collab/` and `converted/` are excluded from rendering in `_quarto.yml`
- Password protection is handled on the server, not in the template
- Never run `deploy` unless explicitly asked — it publishes

## Style

- Python: ruff with `line-length = 99`, `target-version = "py311"`, lint rules `E, F, I, W`
- Python package manager: `uv` (not pip)
