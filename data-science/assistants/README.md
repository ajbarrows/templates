# Assistant-specific project files

Projects created by `create` commit only `AGENTS.md`, which any AI coding assistant can read.
Files specific to one assistant live here instead, and `create` copies them into a new project
when `config.yaml` → `assistants` lists that assistant. They are added to the project's
`.git/info/exclude`, so they stay on the machine that created the project and are never committed.

| Assistant | Files | Installed as |
|---|---|---|
| `claude` | `claude/settings.local.json` | `.claude/settings.local.json` |

## Claude Code

Claude Code reads `AGENTS.md` natively (v2.1.277+), so no `CLAUDE.md` is needed. Adding a
`CLAUDE.md` or `CLAUDE.local.md` to a project stops Claude Code reading `AGENTS.md` unless the
`CLAUDE.md` imports it with `@AGENTS.md`.

`settings.local.json` enforces the data rules rather than just stating them:

- `permissions.deny` `Read(...)` rules block Claude's file tools and recognised shell reads
  (`cat`, `head`, …) of `data/`, `conf/local/`, cached notebook outputs and data-file extensions
- `sandbox.enabled` applies the same paths at the OS level to every shell command Claude runs,
  including Python scripts, `kedro run` and notebooks (on macOS it uses the built-in Seatbelt framework)

Claude Code is a cloud service, so these rules don't follow `AGENTS.local.md`. To relax them for
one project, edit that project's `.claude/settings.local.json`.
