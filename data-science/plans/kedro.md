# Plan: Kedro Project Variant

**Status:** implemented (option B, Kedro 1.7.0). Later change (2026-11-11): marimo was dropped; notebooks use Kedro's Jupyter integration (`kedro jupyter setup`, used from VS Code), so the marimo notes below are historical. Decisions:

| Question | Answer |
|---|---|
| Default? | Kedro is the default for `--lang python` (`python.use_kedro: true`); `--no-kedro` for the plain template |
| Data layout | Keep `raw/interim/processed/external` |
| Pipeline page on the Quarto site | Yes: `quarto/pipeline/` embeds `kedro viz build` output (`make viz-build`) |
| Python+R | Not offered; `--kedro` is Python-only |
| Example pipeline | None shipped; `check-kedro` builds one on synthetic data |
| Ruff | Template settings; Kedro-owned files are excluded so they stay verbatim |
| Logging | `conf/logging.yml` dropped (no file logging), so no `logs/` directory |
| Drift check | `kedro-diff` (data-science root) and `check-kedro` instead of a make target |

The sections below are the original proposal; `README.md` and `CLAUDE.md` describe what was built.

## Context

The Python templates organise a project around path constants in `project_name/config.py`, with scripts and notebooks calling the package however they like. That works for exploratory analysis but gives no structure to multi-stage processing that is re-run as data or parameters change (e.g. large cohort or imaging data).

[Kedro](https://kedro.org) adds that structure:
- a **Data Catalog** (`conf/base/catalog.yml`) that names every dataset with its path, file type and load options
- **pipelines** of plain-function nodes, connected by dataset name
- parameters in `conf/base/parameters.yml` and credentials in `conf/local/`
- `kedro run` for whole or partial pipelines, and `kedro viz` for a picture of the pipeline graph

**Constraint that shapes everything:** `data/` never leaves the machine, and nothing that shows data gets committed or published (see `data-security-guardrails.md`).

## Fit

| Aspect | Assessment |
|---|---|
| Data security | Good. Claude can read `catalog.yml` and node code to see dataset names, paths and formats without opening data. `conf/local/`, log files and Kedro-Viz previews need guarding (see Design). |
| Quarto site | `kedro viz build` exports a static picture of the pipeline (structure only), which can be published safely if previews are off. |
| marimo | Notebooks stay the place for exploring. A marimo cell can load catalog datasets through a `KedroSession`, and settled code moves into `nodes.py` (see `marimo.md`). |
| R | Kedro is Python-only. R steps can only run as subprocess nodes. `targets` (`config.yaml` → `r.use_targets`) is the R counterpart. |
| Re-running steps | Kedro is weaker than `targets` at skipping steps whose inputs haven't changed, so heavy steps still need to be re-run deliberately. |
| Cost | Heavier framework, `src/` layout, friction while exploring. Overhead for a quick analysis; pays off for multi-stage pipelines. |

## Options considered

- **A. Catalog only in the existing template:** add `kedro-datasets` and a `catalog.yml`, load it with Kedro's standalone `DataCatalog`. A modest change, but a half-Kedro setup that differs from Kedro's documentation.
- **B. Separate variant (proposed):** `./create my-project --lang python --kedro` copies a hand-maintained `kedro-project/` template. The plain Python template stays the default for exploratory projects.

Rejected ways to build option B:
- **Run `kedro new` inside `create` and patch the result:** needs network access, rewrites `pyproject.toml` from a script, and breaks without warning when Kedro changes its output.
- **A custom Kedro starter (cookiecutter):** Kedro's official mechanism, but it uses `{{ cookiecutter.x }}` placeholders instead of the token substitution `create` already does, and is harder to read than a plain directory.

## Design (option B)

Reference: `kedro new --tools lint,test,log,data --example n` with Kedro 1.7.0.

### Layout

```
<project>/
├── conf/base/{catalog.yml,parameters.yml}
├── conf/local/                 # credentials; gitignored + claudeignored
├── conf/logging.yml
├── src/<module>/
│   ├── pipelines/              # empty, or one example pipeline (Q5)
│   ├── __init__.py  __main__.py
│   ├── pipeline_registry.py
│   └── settings.py
├── tests/{test_run.py,pipelines/}
├── data/{raw,interim,processed,external}/   # current layout (Q2)
├── notebooks/                  # marimo
├── models/
├── reports/figures/            # → quarto/figures symlink, unchanged
├── logs/
├── quarto/
├── CLAUDE.md  .claudeignore  data/SOURCES.md  .pre-commit-config.yaml
├── .telemetry                  # consent: false
├── Makefile                    # run, viz, format, lint, test, nb, deploy
└── pyproject.toml
```

### 1. Kept exactly as Kedro generates them

These are the files Kedro itself reads. Kedro's docs, `kedro pipeline create` and `kedro run` assume them, so they stay unchanged:

- `src/<module>/{__init__,__main__,settings,pipeline_registry}.py`, `src/<module>/pipelines/__init__.py`
- the `conf/base` + `conf/local` layout, plus `catalog.yml`, `parameters.yml` and `credentials.yml`
- the `[tool.kedro]` block in `pyproject.toml`, which is how the CLI finds the package (`source_dir = "src"`)
- `tests/test_run.py`, `tests/pipelines/`

`conf/logging.yml` stays as Kedro generates it except for the log file location (see section 4).

### 2. Convention changes Kedro doesn't care about

| Change | Why it's safe |
|---|---|
| `data/{raw,interim,processed,external}` instead of `01_raw…08_reporting` | Kedro only knows the paths written in `catalog.yml`. Keeping the current layout means `SOURCES.md`, `.claudeignore` and the deploy safety check work unchanged. |
| Add `models/`, `reports/figures/`, `quarto/` | Plain directories. Figures are saved through the catalog's matplotlib dataset type, so the `quarto/figures` symlink keeps working. |
| Add `CLAUDE.md`, `.claudeignore`, `SOURCES.md`, pre-commit, `Makefile` | Kedro never reads them |
| marimo in `notebooks/` instead of Jupyter | Kedro's Jupyter integration is optional. A marimo cell can use `bootstrap_project` + `KedroSession`, as `tests/test_run.py` does. |
| No `config.py` | The catalog replaces it. `CLAUDE.md` says "use catalog dataset names" instead of "use path constants". |

### 3. Packaging and tooling

| Kedro's default | Change to |
|---|---|
| setuptools; dependencies in both `requirements.txt` and `pyproject.toml` | hatchling, `uv`, `[dependency-groups]`; no `requirements.txt` |
| `jupyterlab`, `notebook`, `ipython` in the main dependencies | `marimo` and `ipykernel` (for Quarto) in the dev group |
| `[project.optional-dependencies] dev` | `[dependency-groups] dev`, matching the other templates |
| ruff: line-length 88, rules `F W E I UP PL T201` | Line-length 99 and `E F I W`, matching the other templates, unless Q6 adopts Kedro's. `T201` (no `print`) fits the data rules. |
| pytest-cov `addopts` | Keep |

Pins: `kedro~=1.7.0`, plus `kedro-datasets` and `kedro-viz` at versions that support it. `kedro_init_version` matches the `kedro` pin.

### 4. Data security

- **Telemetry off.** `kedro new` writes a `[tool.kedro_telemetry] project_id` and asks for consent. The template ships a `.telemetry` file with `consent: false` and drops the `project_id`.
- **Log file.** `conf/logging.yml` writes `info.log` to the project root, and node logs can echo data. Move it to `logs/info.log`; gitignore and claudeignore `logs/`.
- **`.gitignore`.** Merge Kedro's rules (`conf/local/**`, `conf/**/*credentials*`, `.viz`, `.telemetry`, `*.log`) into the template's.
- **`.claudeignore`.** Add `conf/local/`, `logs/`, `.viz/`, and `__marimo__/` (from `marimo.md`).
- **Kedro-Viz.** Dataset previews stay off. The deploy safety check aborts if a Kedro-Viz export in `_site/` contains preview data.
- **`CLAUDE.md`.** Claude may read `conf/base/`, never `conf/local/`. **Claude must not run `kedro run`**, because its output and logs can include data; it may run `kedro pipeline create` and `make test`.

### `create` changes

- Add `--kedro`, valid only with `--lang python` (Q4); it copies `kedro-project/` instead of `python-project/`.
- Rename `src/project_name/` to the module name and substitute `project_name` in `pyproject.toml` (including `[tool.kedro]`), `conf/logging.yml`, `tests/`, `CLAUDE.md` and `SOURCES.md`.
- Quarto site, git, pre-commit and `uv sync` steps unchanged.

### Docs

- data-science `README.md` / `CLAUDE.md`: the variant, when to choose it, and the `make` targets.
- This plan's "Updating Kedro" section, linked from `CLAUDE.md`.

## Updating Kedro

Projects pin their Kedro version, so a template bump never affects existing projects.

### Template bump

1. **Read the release notes.** Kedro's `RELEASE.md` on GitHub; for major versions, its migration guide. Within 1.x, minor releases are meant to be backwards compatible.
2. **Diff Kedro's old template against its new one** with `data-science/kedro-diff <old> <new>`. It generates a reference project with each version, using the same flags as above, and diffs the two. The diff shows only what Kedro changed, not the template's intentional changes.

   ```bash
   #!/usr/bin/env bash
   # kedro-diff <old> <new>: show what changed in Kedro's project template between versions
   set -euo pipefail
   old="$1" new="$2"
   tmp=$(mktemp -d)
   for v in "$old" "$new"; do
       mkdir "$tmp/$v"
       (cd "$tmp/$v" && uvx --from "kedro==$v" kedro new \
           --name ref --tools lint,test,log,data --example n >/dev/null)
   done
   # telemetry project_id differs on every run
   diff -ru -I 'project_id' "$tmp/$old/ref" "$tmp/$new/ref" || true
   ```

3. **Apply the diff:**

   | Diff touches… | Action |
   |---|---|
   | Files kept exactly as generated (section 1, plus `logging.yml`) | Apply; usually applies cleanly with `patch` |
   | `pyproject.toml` | Copy only `[tool.kedro]` keys and dependency floors |
   | `.gitignore` | Merge new entries; check whether each also belongs in `.claudeignore` |
   | `data/0x_*`, `requirements.txt`, Jupyter dependencies | Ignore |

4. **Bump pins:** `kedro`, `kedro_init_version`, and `kedro-datasets` / `kedro-viz`. The last two are separate packages with their own version numbers and break more often than Kedro itself.
5. **Run `make check-kedro-template`**, which builds a scratch project and runs:
   1. `./create scratch --lang python --kedro --dir <tmp>`
   2. `uv sync` and `make test`
   3. `kedro pipeline create smoke` generates into the expected places
   4. `kedro run` on a tiny pipeline using synthetic data made up in the test
   5. `kedro viz build` succeeds and the export contains no dataset previews
   6. a marimo notebook opens a `KedroSession` and loads a catalog dataset

A minor-version bump takes about 15 minutes. Major versions and `kedro-datasets` changes take longer.

### Upgrading an existing project (optional)

1. Bump the pins, then `uv lock --upgrade-package kedro` (and `kedro-datasets`)
2. Apply the same upstream diff to the project's Kedro-owned files
3. Run `kedro run` against the real data yourself, not through Claude

For a major-version jump, follow Kedro's migration guide instead of the diff.

### Maintenance surface

- About six Kedro-owned files, which are small and rarely change upstream
- `kedro-diff` and `check-kedro-template`
- A third copy of `CLAUDE.md`, `.claudeignore`, pre-commit, `SOURCES.md` and the Makefile, alongside `python-project` and `python-r-project`. If that starts to hurt, `create` could copy one shared folder of these files into every template.

## Open questions

1. **Which projects are pushing towards Kedro?**
   - One or two large pipelines → option B.
   - Mostly wanting named datasets everywhere → option A might be enough.
2. **Data layout:** keep `raw/interim/processed/external` (lean), or adopt Kedro's numbered layers?
3. **Pipeline picture on the Quarto site:** add a page for the static Kedro-Viz export?
4. **Python+R:** offer `--kedro` only for `--lang python` at first (lean), or also `python-r` with R steps as subprocess nodes?
5. **Example pipeline:**
   - Ship one small pipeline on synthetic data. Step 5.4 of the update check needs one anyway.
   - Or leave `pipelines/` empty, matching the Quarto site's no-example-content approach.
6. **Ruff settings:** match the other templates (lean), or adopt Kedro's rules, including `T201` (no `print`)?

## Verification

In a scratch project created with `./create --lang python --kedro`:
- `uv sync`, `make test`, `kedro run` (synthetic data) and `kedro viz build` all succeed
- `kedro pipeline create` generates into `src/<module>/pipelines/` and `tests/pipelines/`
- `[tool.kedro]` names the renamed module, and no `project_name` tokens remain
- `.telemetry` has `consent: false`, and no `project_id` is in `pyproject.toml`
- `conf/local/`, `logs/`, `.viz/` and `__marimo__/` are gitignored and in `.claudeignore`
- logs land in `logs/`, not the project root
- a Kedro-Viz export with previews in `_site/` aborts `./deploy`
- `make render` and the `quarto/figures` symlink work as in the plain template
