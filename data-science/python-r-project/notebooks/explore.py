import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell
def _():
    import marimo as mo

    from project_name.config import FIGURES_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR

    # Read data via the config paths; save figures to FIGURES_DIR so the Quarto site can use them.
    return FIGURES_DIR, PROCESSED_DATA_DIR, RAW_DATA_DIR, mo


if __name__ == "__main__":
    app.run()
