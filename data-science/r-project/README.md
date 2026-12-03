# project_name

## Project Structure

```
├── R/
│   ├── config.R        <- All path constants (PROJ_ROOT, DATA_DIR, etc.)
│   ├── load_data.R     <- Data loading entry point
│   └── latex.R         <- write_latex_macros(): numbers for papers
├── container/          <- R container (Rocker base image)
├── data/
│   ├── raw/            <- Original, immutable data
│   ├── interim/        <- Intermediate transformations
│   ├── processed/      <- Final datasets for analysis
│   └── external/       <- Third-party reference data
├── models/             <- Trained models and outputs (gitignored)
├── notebooks/          <- R Markdown notebooks
└── reports/
    ├── figures/        <- Generated figures
    ├── tables/         <- Generated LaTeX tables and numbers.tex for papers
    ├── papers/         <- LaTeX papers (manual: reports/papers/README.md)
    └── quarto/         <- Quarto progress site
```

To share one page of the Quarto site as a single self-contained HTML file:
`reports/quarto/export.py progress/<file>.qmd` (writes `reports/exports/<file>.html`; needs `uv`
and `quarto` on the host).

To start a LaTeX paper: `reports/papers/paper new <slug>` (manual: `reports/papers/README.md`).

R_SECTION

## AI assistants

`AGENTS.md` gives AI coding assistants the project's data rules. To trust a locally running agent
on this machine, copy `AGENTS.local.md.example` to `AGENTS.local.md` (gitignored) and name it there.
