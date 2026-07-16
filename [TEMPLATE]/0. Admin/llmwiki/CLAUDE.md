# <Company Name> — LLM Wiki (schema)

> **Template note:** this is the blank llmwiki from `[TEMPLATE]/`. When
> instantiating it for a portfolio company, replace `<Company Name>`
> here and in `wiki/index.md`, then delete this note.

This folder is a knowledge base built on Andrej Karpathy's **LLM Wiki** pattern: instead of re-deriving knowledge from raw documents on every question (RAG-style), an LLM agent *compiles* sources into structured, interlinked wiki pages so knowledge accumulates and compounds over time. The human chooses sources and asks questions; the LLM maintains the wiki.

## Structure (three layers)

```
llmwiki/
├── CLAUDE.md          ← this file: the schema. How to read and maintain the wiki.
├── raw/               ← layer 1: immutable source material. Never edited after ingest.
│   └── <topic>/
│       └── YYYY-MM-DD-short-slug.md
└── wiki/              ← layer 2: compiled knowledge pages, maintained by the LLM.
    ├── index.md       ← global table of contents. Every page must be listed here.
    ├── log.md         ← append-only log of every wiki operation.
    └── <topic>/
        └── entity-or-concept-name.md
```

Topics are lowercase-kebab-case directories, created as needed. Seeded topics: `companies/`, `people/`, `operations/`, `finance/`, `decisions/`.

## Page format

Every wiki page starts with frontmatter, then standard sections:

```markdown
---
title: Human-Readable Name
topic: companies
created: YYYY-MM-DD
updated: YYYY-MM-DD
sources:
  - ../../raw/<topic>/YYYY-MM-DD-short-slug.md
---

# Title

## Summary
Two to five sentences. What this entity/concept is and why it matters.

## Details
The compiled knowledge. Cite a source for every substantive claim.

## Contradictions & open questions
Where sources disagree or information is missing. Empty section stays present.

## Related
Relative links to other wiki pages. Keep links bidirectional: if A links B, B links A.
```

## Operations

### Ingest (new information arrives)
1. Save the source verbatim into `raw/<topic>/YYYY-MM-DD-short-slug.md` with a one-line header noting where it came from (Telegram message, email, document, meeting). Raw files are **immutable** — never edit one after saving; add a new dated file instead.
2. Create or update every wiki page the source touches — one source often updates several pages.
3. Update cross-references (`## Related`) in both directions.
4. If the source contradicts an existing page, record it under `## Contradictions & open questions` — do not silently overwrite.
5. Add or update the page's entry in `wiki/index.md`.
6. Append one line to `wiki/log.md`: date, operation, pages touched, source.

### Query (answering questions)
Read `wiki/index.md` first, then the relevant pages. Answer from wiki pages and cite them; fall back to `raw/` only when the wiki lacks the answer — and treat that gap as a prompt to ingest/recompile.

### Lint (health check)
Automated: `lint.py` in this folder checks the rules below, and CI
(`.github/workflows/llmwiki-lint.yml` at the repo root) lints **every**
llmwiki in the repository on push and on a weekly schedule. Run it locally
(`python3 lint.py`) after every ingest, before committing. A red CI run means
the wiki's integrity is broken and repairing it takes priority over new
ingests.

The rules:
- Every wiki page is listed in `index.md`; nothing in `index.md` points at a missing page.
- Every relative link resolves; related-links are bidirectional.
- Every page's `sources` point at real files in `raw/`.
- Frontmatter is complete; `updated` dates are accurate.
- Fix what is auto-fixable, report the rest.

## Rules

- The LLM maintains this wiki; the human should never have to hand-edit it.
- `raw/` is append-only and immutable. `wiki/` is living and always safe to rewrite, because it can be recompiled from `raw/`.
- No knowledge lives only in a chat transcript: if it matters, it gets ingested.
- Commit and push after every ingest.
