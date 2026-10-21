import marimo

__generated_with = "0.25.2"
app = marimo.App()


@app.cell
def _():
    import marimo as mo
    from kedro.framework.session import KedroSession
    from kedro.framework.startup import bootstrap_project

    project_path = mo.notebook_dir().parent
    bootstrap_project(project_path)
    session = KedroSession.create(project_path=project_path)
    catalog = session.load_context().catalog
    return (catalog,)


@app.cell
def _(catalog):
    # Datasets defined in conf/base/catalog.yml. Load one with catalog.load("<name>").
    sorted(catalog.keys())
    return


if __name__ == "__main__":
    app.run()
