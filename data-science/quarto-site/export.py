#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""Export one page of the Quarto site as a standalone, self-contained HTML file.

Usage (from the project root, or from reports/quarto/):
    make export PAGE=progress/2026-11-24-model-specification.qmd   # Python projects
    reports/quarto/export.py progress/2026-11-24-model-specification.qmd [-o out.html]

Runs with uv as a standalone script (PyYAML comes from the inline metadata above), so it works
in Python and R projects alike. Python cells run with the project's .venv when it exists.

The page is rendered outside the website project, so it comes without the site's navbar,
sidebar and search, with figures, styles and scripts embedded in one file. It keeps the
site's theme, CSS and author. Default output: reports/exports/<page name>.html (gitignored).

How: the page is copied into a temporary mirror of the project in which everything else is
a symlink and reports/quarto/ has no _quarto.yml. The site runs code cells from
reports/quarto/ (execute-dir: project); a single page runs them from its own folder, so
figures/ and tables/ are linked there too. Code that finds the project root from the working
directory (a parent holding pyproject.toml) works unchanged. Links to other pages of the
site do not work in the export.
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import yaml

SITE = Path(__file__).resolve().parent  # reports/quarto/
ROOT = SITE.parents[1]  # project root
SKIP_IN_SITE = {"_quarto.yml", "_site", ".quarto", "export.py"}
FRONT_MATTER = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def find_page(arg: str) -> Path:
    """The page, given relative to the working directory or to reports/quarto/."""
    for candidate in (Path(arg), SITE / arg):
        if candidate.is_file():
            page = candidate.resolve()
            if SITE not in page.parents:
                sys.exit(f"Not a page of the site (reports/quarto/): {arg}")
            return page
    sys.exit(f"No such page: {arg}")


def link_all(src: Path, dst: Path, skip: set[str]) -> None:
    """Symlink every entry of `src` into `dst`, except those named in `skip`."""
    for entry in src.iterdir():
        if entry.name not in skip:
            (dst / entry.name).symlink_to(entry)


def standalone_front_matter(text: str, site_dir_rel: str) -> str:
    """The page with the site's html format and author merged into its front matter.

    Settings in the page itself win; embed-resources and a table of contents are added.
    """
    site = yaml.safe_load((SITE / "_quarto.yml").read_text())
    match = FRONT_MATTER.match(text)
    meta = (yaml.safe_load(match.group(1)) if match else None) or {}
    body = text[match.end() :] if match else text

    site_html = dict(site.get("format", {}).get("html", {}))
    if "css" in site_html:  # relative to _quarto.yml; make it relative to the page
        css = site_html["css"]
        site_html["css"] = [
            f"{site_dir_rel}/{c}" for c in (css if isinstance(css, list) else [css])
        ]
    page_format = meta.get("format") or {}
    if isinstance(page_format, str):  # e.g. `format: html`
        page_format = {page_format: {}}
    page_html = page_format.get("html") or {}
    meta["format"] = {"html": {**site_html, "embed-resources": True, "toc": True, **page_html}}
    if "author" in site and "author" not in meta:
        meta["author"] = site["author"]
    return "---\n" + yaml.safe_dump(meta, sort_keys=False, allow_unicode=True) + "---\n" + body


def export(page: Path, out: Path) -> None:
    rel = page.relative_to(SITE)  # e.g. progress/<page>.qmd
    with tempfile.TemporaryDirectory(prefix="quarto-export-") as tmp:
        mirror = Path(tmp)
        link_all(ROOT, mirror, {"reports"})
        (mirror / "reports").mkdir()
        link_all(ROOT / "reports", mirror / "reports", {"quarto"})
        site = mirror / "reports" / "quarto"
        site.mkdir()
        link_all(SITE, site, SKIP_IN_SITE | {rel.parts[0]})

        # The page's own folder: real, with its siblings, figures/ and tables/ linked in
        folder = site.joinpath(*rel.parts[:-1])
        folder.mkdir(parents=True, exist_ok=True)
        if folder != site:
            link_all(page.parent, folder, {page.name})
        for name in ("figures", "tables"):
            if not (folder / name).exists() and (SITE / name).exists():
                (folder / name).symlink_to(SITE / name)

        depth = len(rel.parts) - 1
        site_dir_rel = "/".join([".."] * depth) or "."
        copy = folder / page.name
        copy.write_text(standalone_front_matter(page.read_text(), site_dir_rel))

        env = dict(os.environ)
        venv_python = ROOT / ".venv" / "bin" / "python"
        if venv_python.exists():
            env["QUARTO_PYTHON"] = str(venv_python)
        subprocess.run(["quarto", "render", str(copy)], cwd=folder, env=env, check=True)
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(copy.with_suffix(".html"), out)

    if re.search(r"\]\([^)\s]+\.qmd[)#]", page.read_text()):
        print("Note: links to other pages of the site do not work in the export.")
    print(f"Exported {rel} -> {out}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("page", help="page path, relative to reports/quarto/ or to here")
    parser.add_argument("-o", "--output", help="output .html (default: reports/exports/)")
    args = parser.parse_args()
    page = find_page(args.page)
    out = (
        Path(args.output).resolve()
        if args.output
        else ROOT / "reports/exports" / f"{page.stem}.html"
    )
    export(page, out)


if __name__ == "__main__":
    main()
