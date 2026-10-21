# Plan: Integrating marimo Notebooks

**Status:** implemented. Decisions: marimo and Jupyter side by side (nbstripout and `.ipynb` support kept); one starter `notebooks/explore.py` per Python template; nothing interactive is published; no sandbox mode. The pre-commit `marimo check` hook was left out in favour of `make nb-check`.

The sections below are the original proposal.

## Context

The Python templates ship an empty `notebooks/` directory and assume Jupyter: `nbstripout` strips outputs on commit, and each template's `CLAUDE.md` treats `notebooks/` as potentially sensitive because `.ipynb` outputs may contain data.

[marimo](https://marimo.io) notebooks are plain `.py` files with no stored outputs, cells re-run automatically when what they depend on changes, and notebooks run as scripts.

**Constraint that shapes everything:** `data/` never leaves the machine, and nothing that shows data gets committed or published (see `quarto-deploy.md`). marimo stays local; the Quarto site stays the only thing that's published.

## Where marimo fits

| Use | Fit | Notes |
|---|---|---|
| Exploration notebooks in `notebooks/` | Strong | No outputs in git; Claude can read notebooks safely; clean diffs; ruff and pre-commit apply; no hidden state; `from project_name.config import ...` works via `uv run` |
| Notebooks as scripts | Later | `uv run python notebooks/x.py` runs top to bottom; `@app.function` makes functions importable and testable with pytest |
| Local apps (`marimo run`) | Fine, local only | Good for showing results to a collaborator; can't be deployed, because a live app needs the data |
| Embedding in the Quarto site | Skip | `quarto-marimo` and WASM export run Python in the browser, so the data would have to ship to the server; static `marimo export html` bakes outputs into a file the deploy safety check can't inspect |

Publishing keeps the existing pattern: notebooks save figures to `reports/figures/`, and Quarto picks them up through the `quarto/figures/` symlink. Quarto `.qmd` files keep using the Jupyter kernel.

**Scope:** `python-project/` and the Python side of `python-r-project/`. marimo is Python-only, so `r-project/` is unchanged.

**Kedro variant:** if the Kedro variant goes ahead (see `kedro.md`), marimo is its notebook tool too. Notebooks load datasets by catalog name instead of path constants:

```python
from pathlib import Path

from kedro.framework.session import KedroSession
from kedro.framework.startup import bootstrap_project

project_path = Path(__file__).resolve().parents[1]
bootstrap_project(project_path)
with KedroSession.create(project_path=project_path) as session:
    catalog = session.load_context().catalog
```

Settled code moves from the notebook into `src/<module>/pipelines/<name>/nodes.py`.

## Design

### Dependencies and config

- `pyproject.toml` (both Python templates): add `marimo` to the `dev` group.
- Optionally add `[tool.marimo]` settings, such as turning off autorun on startup so heavy notebooks don't load data the moment they open.
- Add `ipykernel` to `dev`. The Python `Makefile` already runs `ipykernel install` for Quarto, but only `ipython` is listed today.

### Makefile

```
make nb        # uv run marimo edit notebooks/
make nb-check  # uv run marimo check notebooks/
```

### Keeping data out of git, Claude and the server

- `.gitignore` and `.claudeignore`: add `__marimo__/`. marimo caches cell outputs there, so it's the one place data can leak.
- `quarto/deploy` safety check: abort if `__marimo__/` or exported marimo HTML ends up in `_site/`.
- `.pre-commit-config.yaml`: add a `marimo check` hook. Whether `nbstripout` stays depends on Q1.

### Docs

- Template `CLAUDE.md`s:
  - `notebooks/*.py` can be read; `__marimo__/` can't.
  - **Claude must not run notebooks**, because their printed output would put data into the conversation. Use `marimo check` instead.
  - `marimo edit --watch` makes the browser pick up edits Claude makes to the file.
- data-science `README.md` / `CLAUDE.md`: document the new commands and the workflow from notebook to `reports/figures/` to Quarto.

## Open questions

1. **Replace Jupyter or keep both?**
   - Lean: make marimo the default and drop `nbstripout` and `.ipynb` support.
   - Keeping both means two sets of rules for `notebooks/` in `CLAUDE.md`, `.gitignore` and pre-commit.
2. **Starter notebook or empty `notebooks/`?**
   - Lean: ship one small `notebooks/00_explore.py` that imports the config paths and shows the save-to-`reports/figures/` pattern. That's the part people get wrong.
   - Alternative: match the Quarto site's "no example content" approach with a scaffold command, like `quarto/new`.
3. **Publish any interactive content?**
   - Lean: no; marimo stays strictly local.
   - If yes, it has to run on aggregated or synthetic data, and needs its own design: what's exported, how the deploy safety check verifies it.
4. **Use marimo's inline-dependency "sandbox" mode?**
   - Lean: no. The project venv is the right environment, because notebooks import the project package, and sandbox mode would duplicate dependencies per notebook.

## Verification

In a scratch project created with `./create`:
- `make nb` opens the editor, and a notebook can import `project_name.config`
- `make nb-check` and the pre-commit hook pass on the starter notebook (if shipped)
- `__marimo__/` is ignored by git and listed in `.claudeignore`
- a `__marimo__/` directory or marimo HTML export in `_site/` aborts `./deploy`
- `make render` still works with the Jupyter kernel
