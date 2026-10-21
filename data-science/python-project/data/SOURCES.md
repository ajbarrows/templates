# Data Sources — project_name

## Classification

| Dataset | Source | Classification | License / DUA | Contains PII? | AI access | Notes |
|---------|--------|----------------|---------------|---------------|-----------|-------|
| | | | | | | |

**AI access** — which AI tools may process the dataset, as allowed by its classification and agreement:
`none` (no AI tool may read it), `local` (only agents trusted in `AGENTS.local.md`, running locally),
or `any`.

### Classification levels

| Level | Description |
|-------|-------------|
| Public | Freely available, no restrictions |
| Internal Unrestricted | Org data, not sensitive, shareable within org |
| Internal Restricted | Requires DUA, IRB, or access approval; do not share |
| Confidential | Identified PII / PHI / commercial IP — maximum care |

## Directory Layout

```
data/
├── raw/        <- Original, immutable source files. Never modify.
├── interim/    <- Transformed but not final; may derive from restricted data.
├── processed/  <- Final analysis-ready datasets.
└── external/   <- Third-party reference data (atlases, normative datasets, etc.)
```

## Access and Download

Describe how to obtain each dataset, including links, credential requirements,
and any required data use agreements. This file is committed to git — do not
paste data here.

## AI Tool Use

`AGENTS.md` tells AI assistants not to read `data/`; if one asks to read a data
file, describe the schema instead. An `AGENTS.local.md` can trust specific local
agents on one machine, but never beyond the AI access recorded above. For
analysis with tools that aren't trusted, use synthetic or anonymized data only.
