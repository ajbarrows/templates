# AGENTS.md — project_name

Instructions for AI coding assistants working in this repository.

## Data access policy

The rules below apply to every AI assistant working in this project. They can be relaxed on one
machine by an `AGENTS.local.md` in the project root (gitignored; see `AGENTS.local.md.example`).
Follow it only if it exists and names you as a trusted agent; otherwise these rules apply in full.
Data-use agreements apply to every agent, trusted or not.

## Data rules

- **Never read files in `data/`** — use path constants from `R/config.R` in code instead
- **Never include data file contents in responses** — describe schemas and column names only
- **Never suggest committing data files** — they are gitignored by design

If uncertain whether something is sensitive, assume it is.

## Project Structure

```
project_name/
├── R/
│   ├── config.R         <- All path constants (PROJ_ROOT, DATA_DIR, etc.)
│   ├── load_data.R      <- Data loading entry point
│   └── latex.R          <- write_latex_macros(): numbers for papers
├── container/           <- R container: Dockerfile, apptainer.def, packages.R, run
├── data/
│   ├── raw/             <- Original, immutable inputs — never modify
│   ├── interim/         <- Intermediate transformations
│   ├── processed/       <- Final analysis-ready data
│   └── external/        <- Third-party reference data
├── models/              <- Trained models (gitignored)
├── notebooks/           <- R Markdown notebooks
├── reports/figures/     <- Generated figures
├── reports/tables/      <- Generated LaTeX tables and numbers.tex for papers
├── reports/papers/      <- LaTeX papers (manual: reports/papers/README.md)
└── reports/quarto/      <- Quarto site, for progress updates only
```
R_SECTION

## Quarto

`reports/quarto/export.py <page>.qmd` exports one page of the site as a standalone HTML file in
`reports/exports/` (needs `uv` and `quarto` on the host).

## Configuration

All paths are defined in `R/config.R` using `here::here()`. Use these constants — never hardcode paths. Credentials go in `.Renviron` (gitignored).

## Papers

LaTeX papers live in `reports/papers/<slug>/`; the manual is `reports/papers/README.md`.

- Body text goes in `sections/`; `venues/<journal>.tex` holds only a journal's layout and front matter
- Never edit `rounds/` (frozen versions sent to co-authors), except `ROUND.md` and `feedback/`
- Results quoted in the text come from `reports/tables/numbers.tex`, written by the pipeline with `write_latex_macros()` (`R/latex.R`; path `TABLES_DIR`); never type a result into the text or edit that file by hand
- Figures are `\includegraphics{<path inside reports/figures/>}`; generated tables are `.tex` files in `reports/tables/`
- `reports/papers/paper new <slug>` starts a paper; `make round` (in the paper) commits and tags, so run it only when asked

## Publishing

Never publish the rendered site (`reports/quarto/_site/`) or page exports (`reports/exports/`) anywhere unless explicitly asked.
