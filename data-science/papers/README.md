# Papers

This folder holds the project's LaTeX papers. The tools here do three things:

- **Use the pipeline's outputs in place.** Figures in `reports/figures/`, tables in
  `reports/tables/` and the numbers quoted in the text come straight from the pipeline, with no
  copies or symlinks.
- **Keep one text for every journal.** The text is written once, in `sections/`. Each journal
  gets a short *venue* file with its own template.
- **Freeze every version you send around.** A *round* is a frozen copy of the paper: its PDF,
  a PDF marking the changes since the last round, and a self-contained source with exactly the
  figures it used. Rounds are committed and tagged, so later pipeline runs can't change what
  co-authors saw.

Contents:

- [Words used here](#words-used-here)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [What's in a paper's folder](#whats-in-a-papers-folder)
- [Step by step](#step-by-step): [start](#1-start-a-paper) ·
  [journal](#2-set-up-the-journal) · [write](#3-write) · [figures](#4-figures) ·
  [tables](#5-tables) · [numbers](#6-numbers-in-the-text) · [draft](#7-build-the-draft) ·
  [send a round](#8-send-a-round-to-co-authors) · [feedback](#9-collect-feedback) ·
  [next round](#10-merge-the-feedback-and-send-the-next-round) · [submit](#11-submit) ·
  [revise](#12-revise-after-review) · [another journal](#13-move-to-another-journal)
- [Command reference](#command-reference)
- [Rules](#rules)
- [Editor setup](#editor-setup-vs-code-or-positron)
- [Troubleshooting](#troubleshooting)

## Words used here

| Word | Meaning | Lives in |
|---|---|---|
| **paper** | One manuscript, with its text, bibliography and history | `reports/papers/<slug>/` |
| **venue** | A journal's layout: its document class, front matter and reference style. The text isn't in it | `venues/<venue>.tex` |
| **draft** | What you're editing now. Rebuilt whenever you like, never sent | `build/<venue>.pdf` |
| **round** | One version sent to co-authors, frozen. A submission is a round with a label | `rounds/v03-<venue>[-<label>]/` |

Rounds are numbered across the whole paper (v01, v02, …), whatever the venue. Moving to a new
journal continues the same history.

## Requirements

TeX Live or MacTeX, which include `latexmk`, `latexpand`, `latexdiff`, `pdflatex` and `bibtex`;
`python3` (any version from 3.9); and `git`. To check:

```bash
latexmk -v && latexpand --version && latexdiff --version && python3 --version
```

## Quick start

```bash
make new-paper NAME=aim1-main        # from the project root (or: reports/papers/paper new aim1-main)
cd reports/papers/aim1-main
make                                 # build the draft: build/article.pdf
# ... write in sections/, run the pipeline ...
make round                           # freeze v01 to send around (commits and tags it)
# ... merge feedback ...
make round                           # v02, with diff.pdf showing the changes since v01
make round LABEL=submitted           # the version you submit
```

## What's in a paper's folder

```
reports/papers/
├── README.md            <- this manual
├── paper                <- the command behind every `make` target below
├── _template/           <- copied by `make new-paper`; edit it to change future papers
└── aim1-main/           <- one paper
    ├── Makefile         <- VENUE (the current journal) and the commands
    ├── latexmkrc        <- where LaTeX finds figures, tables and journal style files
    ├── sections/        <- THE TEXT: abstract.tex, introduction.tex, methods.tex, ...
    ├── venues/          <- one file per journal: article.tex, jama.tex, ...
    ├── styles/          <- journal .cls, .sty and .bst files
    ├── refs.bib         <- the bibliography, shared by every venue
    ├── build/           <- drafts and diffs (not committed; safe to delete)
    └── rounds/          <- every version you sent (committed; never edit)
        └── v03-jama-submitted/
            ├── paper.pdf    <- exactly what was sent
            ├── diff.pdf     <- changes since the previous round
            ├── ROUND.md     <- date, venue, git tag, who it went to, what changed
            ├── feedback/    <- what came back
            └── source/      <- main.tex (one flattened file) + the figures and styles it used
```

The paper finds `reports/figures/` and `reports/tables/` through `latexmkrc`, so it uses them
without symlinks.

## Step by step

### 1. Start a paper

From the project root:

```bash
make new-paper NAME=aim1-main
```

The name uses lowercase letters, digits and hyphens. The new paper starts with one venue,
`venues/article.tex`, a plain article layout for drafts before you pick a journal. Your
`git config user.name` is filled in as the author.

All the remaining steps run inside the paper's folder: `cd reports/papers/aim1-main`.

### 2. Set up the journal

When you know the journal (say JAMA):

1. Copy the journal's class, style and bibliography-style files (`.cls`, `.sty`, `.bst`) into
   `styles/`.
2. Copy the venue file: `cp venues/article.tex venues/jama.tex`.
3. In `venues/jama.tex`, change only the preamble and front matter to the journal's template:
   `\documentclass`, packages, title and author block, `\bibliographystyle`. Keep the
   `\input{sections/...}` lines and the `\IfFileExists{numbers.tex}...` line.
4. In the `Makefile`, set `VENUE ?= jama`.

The journal's sample `.tex` file shows what its front matter needs. Copy that part into the venue
file, and don't copy its example text.

If one venue needs different text (a shorter abstract, say), add a file for it, such as
`sections/abstract-short.tex`, and `\input` that file in that venue only.

### 3. Write

Write in `sections/*.tex`. Add a section by creating the file and adding an `\input` line to
each venue file.

Cite from `refs.bib` with `\citep{key}` / `\citet{key}` (natbib, as in `article.tex`).
Export the bibliography from your reference manager to `refs.bib`.

### 4. Figures

The pipeline saves figures in `reports/figures/`. Refer to them by their path inside that
folder, without the extension:

```latex
\includegraphics[width=\linewidth]{effects}        % reports/figures/effects.pdf
\includegraphics[width=\linewidth]{aim1/effects}   % reports/figures/aim1/effects.pdf
```

A figure drawn by hand for this paper only (a study diagram, say) can go in a folder inside the
paper, such as `figures/`. Refer to it as `figures/design`.

### 5. Tables

Tables the pipeline makes go in `reports/tables/` as `.tex` files and are included by name:

```latex
\begin{table}[ht]
  \caption{Sample characteristics.}\label{tab:sample}
  \input{tab_sample}          % reports/tables/tab_sample.tex
\end{table}
```

Write the table body only (the `tabular`), so each venue keeps its own caption and placement.
With pandas, `df.to_latex("reports/tables/tab_sample.tex", index=False)` (for booktabs rules, the
template loads `booktabs`). In a Kedro project, return the string from a node and save it with a
`text.TextDataset` entry, as in step 6.

### 6. Numbers in the text

Never type a result into the text. The pipeline writes each number as a LaTeX macro in
`reports/tables/numbers.tex`, and the text uses the macro:

```latex
We enrolled \nSubjects{} participants (mean age \meanAge{} years).
```

When the data change, rerun the pipeline and rebuild. The text updates itself, and the next
round's `diff.pdf` marks every number that changed.

**Python** (`<module>/latex.py`):

```python
from my_project.config import TABLES_DIR
from my_project.latex import write_latex_macros

write_latex_macros(
    {"nSubjects": len(df), "meanAge": f"{df['age'].mean():.1f}"},
    TABLES_DIR / "numbers.tex",
)
```

**Kedro** (`src/<package>/latex.py`): a node returns the file's text, and the catalog saves it.

```python
from my_project.latex import latex_macros

def paper_numbers(df: pd.DataFrame) -> str:
    return latex_macros({"nSubjects": len(df), "meanAge": f"{df['age'].mean():.1f}"})
```

```yaml
# conf/base/catalog.yml
paper_numbers:
  type: text.TextDataset
  filepath: reports/tables/numbers.tex
```

**R** (`R/latex.R`, run in the container):

```r
source(here::here("R", "latex.R"))
write_latex_macros(
  list(nSubjects = nrow(df), meanAge = sprintf("%.1f", mean(df$age))),
  file.path(TABLES_DIR, "numbers.tex")
)
```

Rules for numbers:

- Names contain **letters only**: `nSubjects`, `meanAge`, `pInteraction`. No digits or
  underscores. That's a LaTeX rule.
- Give whole numbers as integers; they get a thousands separator (`1,234`). **Format every other
  number yourself** (`f"{x:.2f}"`, `sprintf("%.2f", x)`). The helpers refuse unformatted
  decimals, because the number of decimal places is a decision for the paper.
- Text can carry LaTeX: `"$p < .001$"`.
- Always write `\name{}` with the empty braces. Without them, LaTeX swallows the space after the
  number.
- One pipeline output can hold all the numbers. For several (`numbers-aim1.tex`, …), add an
  `\IfFileExists` line for each to the venue files.

### 7. Build the draft

```bash
make           # build/<venue>.pdf; warns about undefined citations or references
make watch     # rebuild on every save (Ctrl-C to stop)
```

Build a different venue without changing the Makefile: `make VENUE=article`.

The draft is for you. Don't send a file from `build/`: send a round.

### 8. Send a round to co-authors

```bash
make round
```

This takes a few seconds and:

1. builds the draft, and stops if LaTeX fails
2. writes `rounds/vNN-<venue>/source/`: one flattened `main.tex` (sections, tables, numbers and
   bibliography inlined) plus exactly the figures and style files the build used, copied from
   `reports/figures/` and `styles/`
3. compiles `paper.pdf` **from that frozen source** in a clean environment, which shows that the
   source is complete on its own
4. makes `diff.pdf`: the previous round's text against this one, with deletions in red and
   additions in blue, numbers included (not in round 1)
5. writes `ROUND.md`, listing the figures, tables and style files that changed since the
   previous round (`diff.pdf` marks text and numbers but not figure changes) and any undefined
   citations or references
6. commits the paper's folder, and only that folder, and tags the commit `paper/<slug>/vNN`

Then:

1. Open `ROUND.md` and fill in **Sent to** (names) and **Notes** (what you asked them to look
   at).
2. Send `paper.pdf`, and `diff.pdf` from round 2 on.
3. Commit the edited `ROUND.md` whenever you like, for example with the next round.

### 9. Collect feedback

Save whatever comes back in **that round's** `feedback/` folder, named `<who>-<date>.<ext>`:

```
rounds/v03-jama/feedback/jsmith-2026-12-10.pdf
rounds/v03-jama/feedback/mlee-2026-12-12.docx
rounds/v03-jama/feedback/notes-from-meeting.md
```

`make rounds` lists the rounds and how much feedback each has.

### 10. Merge the feedback and send the next round

Edit `sections/` and rerun the pipeline as needed. Then check your changes against the round
the feedback was on:

```bash
make diff FROM=v03     # build/diff-v03-draft.pdf: the current draft against round v03
```

When it's ready, `make round` again. The new round's `diff.pdf` shows co-authors what changed
since their version.

### 11. Submit

Cut the round you submit with a label:

```bash
make round LABEL=submitted     # rounds/v05-jama-submitted/
```

Upload `paper.pdf` and the contents of `source/`. The flattened `main.tex` is the single-file
source that most journals and arXiv ask for, and the figures are next to it.

### 12. Revise after review

Keep working in `sections/` and cutting rounds for co-authors as before. For the reviewers'
marked-up manuscript, compare the submitted round with the revision:

```bash
make diff FROM=v05 TO=v08      # build/diff-v05-v08.pdf
```

and label the resubmission: `make round LABEL=r1`.

### 13. Move to another journal

Set up the new venue (step 2) and point the `Makefile` at it (`VENUE ?= plos`). The next round is
`v09-plos`. Numbering continues, and `diff.pdf` compares it with the last journal's version.

## Command reference

Run inside a paper's folder:

| Command | Does |
|---|---|
| `make` | Build the draft: `build/<venue>.pdf` |
| `make VENUE=x` | Build venue `x` this once |
| `make watch` | Rebuild on every save |
| `make round` | Freeze, commit and tag the next round |
| `make round LABEL=submitted` | The same, with a label in the round's name |
| `make diff FROM=v03` | Changes from round 3 to the current draft: `build/diff-v03-draft.pdf` |
| `make diff FROM=v03 TO=v05` | Changes between two rounds: `build/diff-v03-v05.pdf` |
| `make rounds` | List rounds and their feedback |
| `make clean` | Delete `build/` |
| `make help` | List the commands |

From the project root: `make new-paper NAME=<slug>`. Every command is also available directly
(`../paper --help`). One option exists only there: `../paper round --no-commit` saves a round
without committing it.

Rounds can be written `3`, `v03` or `v03-jama`.

## Rules

- **Text goes in `sections/`, layout in `venues/`.** If you're editing body text in a venue
  file, it belongs in a section.
- **Never edit anything in `rounds/`** except `ROUND.md` and `feedback/`. A round is a record of
  what was sent.
- **Never edit `reports/tables/numbers.tex` by hand.** The next pipeline run overwrites it.
  Change the pipeline instead.
- **Never send a file from `build/`.** Cut a round instead. It's the only way to know later
  exactly what someone saw.
- **Don't copy a paper's folder to make a version.** Versions are rounds. Variants for a journal
  are venues.
- `make round` commits only the paper's folder. Commit pipeline code and `reports/` changes
  as usual. If figures or tables had uncommitted changes, `ROUND.md` says so, and the copies in
  the round's `source/` are the record.

## Editor setup (VS Code or Positron)

The LaTeX Workshop extension runs LaTeX from the folder of the file it builds (`venues/`), so
`\input{sections/...}` isn't found. To have it build through the paper's Makefile instead, add
this to your user `settings.json`:

```json
"latex-workshop.latex.recipes": [
  { "name": "paper (make)", "tools": ["paper-make"] }
],
"latex-workshop.latex.tools": [
  {
    "name": "paper-make",
    "command": "make",
    "args": ["-C", "%DIR%/..", "VENUE=%DOCFILE%"]
  }
],
"latex-workshop.latex.outDir": "%DIR%/../build"
```

Open a venue file (`venues/jama.tex`) and build. The PDF opens from `build/`, and SyncTeX
(click to jump between PDF and source) works because `latexmkrc` turns it on. You can also skip
the extension's build and run `make watch` in a terminal.

## Troubleshooting

**`LaTeX failed in …`.** The lines shown are the first errors, as `file:line: message`, and the
full log is in `build/<venue>.log`. Fix the source and rerun. If latexmk still complains after
the fix, run `make clean`.

**`File 'x.pdf' not found` for a figure.** The name is relative to `reports/figures/`: for
`reports/figures/aim1/x.pdf` write `aim1/x`. Check that the pipeline has written the file.

**`Undefined control sequence` at a number such as `\nSubjects{}`.**
`reports/tables/numbers.tex` doesn't exist yet or lacks that name. Run the pipeline.

**`Command \x already defined`.** A number's name collides with a LaTeX command (`\big`, `\c`,
`\H`, …). Rename it in the pipeline, for example with an `n` or `p` prefix.

**`two inputs would both be source/x`.** Two files with the same name, one in
`reports/figures/` and one in `reports/tables/` or `styles/`, were both used. Rename one.

**`several venues …; name one`.** The paper has more than one venue file and the command didn't
name one. Set `VENUE` in the `Makefile` (or pass `VENUE=x`).

**`make round` says the round is saved but not committed.** Usually a pre-commit hook failed.
The round is complete in `rounds/`. Fix what the message shows, then run the `git add …` /
`git commit …` / `git tag …` line it prints. Don't run `make round` again, because that would
create the next round.

**A round was cut by mistake (not sent yet).** Remove its folder and tag, then commit:

```bash
git rm -r rounds/v04-jama && git tag -d paper/<slug>/v04 && git commit -m "Remove round v04"
```

The next `make round` reuses the number.

**`diff.pdf` is missing (a warning said latexdiff failed).** latexdiff can't mark up some
constructs, such as complex tables or unusual macros. The round itself is fine. Send `paper.pdf`
alone, or try `make diff` between other rounds.

**biblatex.** BibTeX with natbib is the tested setup. For a venue using biblatex/biber,
`make round` copies the `.bib` files and `.bbl` into `source/` so it can compile there, but that
path hasn't been tested yet.
