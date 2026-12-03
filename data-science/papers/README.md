# Papers

This folder holds the project's LaTeX papers. The tools here do three things:

- **Use the pipeline's outputs in place.** Figures in `reports/figures/`, tables in
  `reports/tables/` and the numbers quoted in the text come straight from the pipeline, with no
  copies or symlinks.
- **Keep one text for every journal.** The text is written once, in `sections/`. Each journal
  gets a short *venue* file with its own template.
- **Freeze every version you send around.** A *round* is a frozen copy of the paper: its PDF, a
  Word version for co-authors who don't use LaTeX, a PDF marking the changes since the last
  round, and a self-contained source with exactly the figures it used. Rounds are committed and
  tagged, so later pipeline runs can't change what co-authors saw.

Contents:

- [How to use it](#how-to-use-it): the routine on one page
- [Words used here](#words-used-here)
- [Requirements](#requirements)
- [What's in a paper's folder](#whats-in-a-papers-folder)
- [Step by step](#step-by-step): [start](#1-start-a-paper) ·
  [journal](#2-set-up-the-journal) · [write](#3-write) · [figures](#4-figures) ·
  [tables](#5-tables) · [numbers](#6-numbers-in-the-text) · [draft](#7-build-the-draft) ·
  [send a round](#8-send-a-round-to-co-authors) · [feedback](#9-collect-feedback) ·
  [next round](#10-merge-the-feedback-and-send-the-next-round) · [submit](#11-submit) ·
  [revise](#12-revise-after-review) · [another journal](#13-move-to-another-journal)
- [Command reference](#command-reference)
- [Rules](#rules)
- [Keeping manuscripts out of the project's repository](#keeping-manuscripts-out-of-the-projects-repository)
- [Figures made on another machine](#figures-made-on-another-machine)
- [Other folders: tables, styles, a bibliography elsewhere](#other-folders-tables-styles-a-bibliography-elsewhere)
- [Editor setup](#editor-setup-vs-code-or-positron)
- [Troubleshooting](#troubleshooting)

## How to use it

The whole routine in one place. The numbered sections below have the details.

Everything happens in the paper's folder:

```bash
cd reports/papers/<slug>         # e.g. reports/papers/aim1-main
```

### Starting a paper (once)

```bash
make new-paper NAME=aim1-main    # from the project root; any project: reports/papers/paper new aim1-main
```

Then set up the journal (see [step 2](#2-set-up-the-journal)): its class files in `styles/`, a
venue file in `venues/`, and `VENUE` in the `Makefile`.

### Writing a version

1. **Get the latest results.** Run the pipeline, or sync its outputs, so `reports/figures/`,
   `reports/tables/` and `numbers.tex` are current.
2. **Edit the text** in `sections/`. Title, authors and journal setup are in `venues/<venue>.tex`
   and rarely change.
3. **Check as you go:**
   ```bash
   make             # build the draft → build/<venue>.pdf
   make watch       # or rebuild every time you save (Ctrl-C to stop)
   ```
   `build/` is scratch space. Look at it, never send from it.
4. **See what you've changed since the last round** (optional):
   ```bash
   make diff FROM=v05     # → build/diff-v05-draft.pdf, changes in red and blue
   ```

### Sending it around

```bash
make round
```

This freezes the next round, `rounds/vNN-<venue>/`, then commits and tags it. Inside:

| File | What to do with it |
|---|---|
| `paper.pdf` | Send it |
| `paper.docx` | Send it to co-authors who use Word |
| `diff.pdf` | What changed since the last round; worth sending too |
| `ROUND.md` | Fill in **Sent to** and **Notes** |
| `source/` | The frozen source, with only the figures it used and a `references.bib` of only the cited entries |
| `feedback/` | Where replies go (below) |

### When feedback comes back

1. Save each reply in **that round's** `feedback/`, e.g.
   `rounds/v06-<venue>/feedback/jsmith-2026-12-15.docx`.
2. Copy their edits into `sections/` by hand. Their files are for reading; `sections/` is always
   the master copy.
3. Repeat from [Writing a version](#writing-a-version). The next `make round` is vNN+1, with a diff
   against the round they read.

`make rounds` lists every round and how much feedback each has.

### Submitting and revising

```bash
make round LABEL=submitted       # → rounds/vNN-<venue>-submitted/
```

Upload `paper.pdf`. If the journal wants source files, upload the contents of that round's
`source/`: one flattened `main.tex`, the figures, style files and `references.bib`.

After review, `make diff FROM=<submitted round> TO=<latest round>` gives the marked-up
manuscript reviewers ask for. Label the resubmission with `make round LABEL=r1`.

### Rules worth remembering

- Write only in `sections/`. In `rounds/`, edit nothing but `ROUND.md` and `feedback/`.
- Don't copy folders to make versions: `make round` is the version.
- Moving to another journal: a new venue file and `VENUE` in the `Makefile`
  ([step 13](#13-move-to-another-journal)). Round numbering continues.
- When something breaks, the error gives the file and line; see
  [Troubleshooting](#troubleshooting).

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

TeX Live or MacTeX, which include `latexmk`, `latexpand`, `latexdiff`, `pdflatex`, `bibtex`
and `biber`; `python3` (any version from 3.9); and `git`. [pandoc](https://pandoc.org) makes the
Word versions; without it, rounds have no `paper.docx`. To check:

```bash
latexmk -v && latexpand --version && latexdiff --version && python3 --version && pandoc --version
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
            ├── paper.docx   <- the same, converted to Word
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
file, and don't copy its example text. Also copy where it prints the reference list. With
**biblatex** (`\addbibresource` or a class that loads biblatex), `\bibliography{...}` only loads
the library: the list appears only where the venue says `\printbibliography`, usually after the
back matter and before any appendix. With BibTeX, `\bibliography{refs}` prints it.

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
4. converts the same source to `paper.docx` with pandoc (see [Word versions](#word-versions))
5. makes `diff.pdf`: the previous round's text against this one, with deletions in red and
   additions in blue, numbers included (not in round 1)
6. writes `ROUND.md`, listing the figures, tables and style files that changed since the
   previous round (`diff.pdf` marks text and numbers but not figure changes), the commit of the
   analysis code that made the figures, and any undefined citations or references
7. commits the paper's folder, and only that folder, to the git repository the paper is in, and
   tags the commit `paper/<slug>/vNN`

Then:

1. Open `ROUND.md` and fill in **Sent to** (names) and **Notes** (what you asked them to look
   at).
2. Send `paper.pdf` (or `paper.docx` to Word users), and `diff.pdf` from round 2 on.
3. Commit the edited `ROUND.md` whenever you like, for example with the next round.

#### Word versions

`paper.docx` is pandoc's conversion of the round's source. Text, sections, figures, tables,
citations and the generated numbers come through, but the journal's layout doesn't, and complex
tables can come out rough. Check it before you send it. Put a `.csl` citation style file in the
paper's folder (for example `apa.csl` from the
[Zotero style repository](https://www.zotero.org/styles)) to change the citation style. The
default is Chicago author-date. `make docx` converts the current draft to `build/<venue>.docx`,
which is useful for checking the conversion.

When co-authors send back an edited `.docx`, merge their changes into `sections/` by hand. The
Word file is a copy for reading, not a source.

#### Bibliography in a round

Every round's `source/` has `references.bib`, a fixed copy of just the entries the paper cites,
taken from your library when the round was cut. With biblatex the frozen `main.tex` points at it,
so the round compiles without your library; with BibTeX the formatted bibliography is already in
`main.tex`, and `references.bib` is the standalone file journals ask for. Later changes to your
library don't touch it. `ROUND.md` says how many references it holds.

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
source that most journals and arXiv ask for, with the figures and `references.bib` (cited entries
only) next to it.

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
| `make docx` | Convert the draft to Word: `build/<venue>.docx` |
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

## Keeping manuscripts out of the project's repository

`make round` commits to whichever git repository the paper's folder is in. By default that's the
project's repository. To keep manuscripts out of it, for example because the analysis repository
is shared and the drafts shouldn't be, give the papers a repository of their own:

```bash
cd reports/papers
git init
git add -A && git commit -m "Start papers repository"
```

and add `reports/papers/` to the project's `.gitignore`, so the project repository ignores the
whole folder. Rounds are then committed and tagged in the papers repository. Push it to a private
remote if you want a backup; otherwise it exists only on this machine.

The papers still record which analysis code made their figures. Each round's `ROUND.md` has an
**Analysis code** line with the project repository's commit (`git log -1`) and whether the code
had uncommitted changes. So the paper points to the code, and the code repository contains nothing
of the paper.

## Figures made on another machine

If the pipeline runs elsewhere (a cluster, say) and only its outputs are copied here, there's no
project repository on this machine to ask for the commit. Have the copying script write it to
`reports/CODE_VERSION`, one line, and rounds will use that:

```bash
# after the rsync of reports/figures/ etc.
ssh cluster 'cd path/to/project && echo "commit $(git log -1 --format="%h (%cs)")$(git status --porcelain --untracked-files=no -- . | grep -q . && echo ", with uncommitted changes")"' > CODE_VERSION
```

Run it from `reports/`, as the copy is. A project repository on this machine, if there is one,
takes precedence over the file.

## Other folders: tables, styles, a bibliography elsewhere

`latexmkrc` lists the folders LaTeX searches, and `make round` reads the same list, so changing
it is all it takes:

```perl
# generated tables kept in reports/supplement/ instead of reports/tables/
ensure_path('TEXINPUTS', './styles', '../../figures', '../../supplement');
# a reference manager's export outside the project, e.g. ~/zotero.bib (biblatex or BibTeX).
# Both lines: ensure_path tells biber/bibtex, @BIBINPUTS tells latexmk, which otherwise
# decides the .bib is missing and silently skips the bibliography.
ensure_path('BIBINPUTS', "$ENV{HOME}");
push @BIBINPUTS, "$ENV{HOME}";
```

Paths are relative to the paper's folder; use double quotes for `$ENV{HOME}`. Files in these
folders are named by their path inside the folder, as in step 4.

While you draft, cite anything in the library. A round doesn't depend on it: see
[Bibliography in a round](#bibliography-in-a-round).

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

**Citations work but there's no reference list.** The venue uses biblatex and has no
`\printbibliography`. Add it where the list belongs (see [step 2](#2-set-up-the-journal)).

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

**Every citation undefined.** The bibliography wasn't processed. If `build/<venue>.blg` doesn't
exist, latexmk skipped it because it couldn't find the `.bib`: a `.bib` outside the paper needs
both the `ensure_path('BIBINPUTS', ...)` and the `push @BIBINPUTS, ...` line in `latexmkrc` (see
[Other folders](#other-folders-tables-styles-a-bibliography-elsewhere)). If the `.blg` exists,
look for `ERROR` in it.

**biber: `extracting arm64 binary with lipo failed`.** TeX Live 2026's universal `biber` calls
`lipo -extract_family`, which newer macOS versions don't accept. Extract the Apple Silicon binary
once, to a folder that comes before TeX Live on your `PATH`:

```bash
lipo -thin arm64 /Library/TeX/texbin/biber -output ~/.local/bin/biber
```

Repeat after a TeX Live update replaces biber.
