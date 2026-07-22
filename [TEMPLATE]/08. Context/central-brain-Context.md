# Central Brain — Context

**Folder:** `8. Context/`  
**Status:** template  
**Last allocated from:** `0. Admin/` (Company Index, Agents charter, llmwiki schema, root operating posture)

This file is the operating brain for **standing company context** — narrative and session orientation that sits beside the structured Company Index and the compounding llmwiki. Use this folder so agents and the owner share the same working picture without stuffing chat transcripts or duplicating index fields.

---

## Purpose

Hold living context that answers: *how we work this company day to day*, *what matters right now*, and *what an agent should assume* — without replacing:

| System | Still the authority for |
|---|---|
| `0. Admin/company-index.toml` | Identity, ownership, contact, people roster, brand, online, finance settings, tools |
| `0. Admin/llmwiki/` | Compiled durable knowledge (entities, decisions, finance/ops concepts) |
| `9. Databases/` | Records: contacts, deals, activities, tasks, documents, transactions |
| `0. Admin/Agents/` | Role missions, cadences, guardrails, worklog |
| Pillar folders `1.`–`5.` | Domain working docs |
| `6. Reports/` | Dated digests and snapshots |
| `7. Documents/` | File vault + register |

**Context = orientation layer.** Index = facts. Wiki = compounded knowledge. Databases = operational records.

## Pillar tagging

Context is usually company-wide. If a context note is registered as a document or task, tag pillars it affects, or leave tasks to Chief of Staff for cross-pillar triage.

## Owning / contributing roles

| Role | Responsibility |
|---|---|
| **Chief of Staff** | Keep “current priorities” and board-oriented context honest; surface decisions needed |
| **All roles** | May add short context notes when they change how *any* session should behave; durable facts still go index/wiki first |
| **Owner** | Preferences, risk tolerance, non-negotiables — recorded here or in wiki `decisions/` when standing |

## Company Index & form (allocated instructions)

Before trusting any contextual claim about *who the company is*:

1. Prefer `0. Admin/company-index.toml`.
2. If facts are missing, use `0. Admin/company-index-form.md` procedure — collect answers, transcribe, set `meta.status = "active"`, run `validate_company_index.py`, ingest durables into llmwiki, commit/push.
3. **Never write secrets** into context files, the form, or the index — note where credentials live (`[tools]`, password manager names).
4. When a fact changes: **index first**, bump `meta.updated`, then update context notes that referred to the old fact.

## What lives in this folder

Recommended starter notes (create as needed when the company is instantiated):

| File (example) | Contents |
|---|---|
| `standing-preferences.md` | Owner preferences for tone, risk, approval defaults, communication |
| `current-priorities.md` | What matters this week/month (link to task ids when possible) |
| `operating-notes.md` | How Telegram/Claude sessions should behave for *this* company |
| `open-questions.md` | Ambiguities waiting on the owner (also flag in wiki contradictions) |

Do **not** store: passwords; the only copy of a company fact that belongs in the index; the only copy of knowledge that belongs in the wiki; primary records that belong in CSVs.

## Reads / writes

| Resource | Access |
|---|---|
| This folder | Read/write orientation notes |
| `0. Admin/company-index.toml` | Read first for facts |
| `0. Admin/llmwiki/` | Query for knowledge; ingest when context hardens into durable fact |
| `9. Databases/tasks.csv` | Link priorities to real work; Chief of Staff triages |
| `0. Admin/Agents/README.md` + roles | How agents run |
| `0. Admin/Agents/worklog.md` | Audit of agent runs (not a substitute for context notes) |

## How an agent session should use Context

1. Read **this central brain**, then any `current-priorities` / `standing-preferences` notes in this folder.
2. Read **Company Index** for identity and settings.
3. Read **your role file** under `0. Admin/Agents/roles/`.
4. Read **open tasks** assigned to you.
5. For knowledge questions: `llmwiki/wiki/index.md` first (per llmwiki schema), not raw chat history.
6. End of run: update tasks, ingest durables to wiki, append worklog, commit/push — and refresh context notes if priorities or preferences changed.

## llmwiki rules allocated here (memory discipline)

From `0. Admin/llmwiki/CLAUDE.md`:

- Raw sources are immutable under `raw/`; wiki pages are living compilations.
- No knowledge lives only in a chat transcript — if it matters, ingest it.
- Contradictions go under wiki `## Contradictions & open questions`, not silent overwrite.
- Run `lint.py` after ingests; CI also lints every llmwiki in the repo.

Context notes may *point at* wiki pages; they should not fork a second unmaintained encyclopedia.

## Shared agent guardrails (always apply)

From `0. Admin/Agents/README.md`:

- Validators are law: databases, company index, llmwiki lint.
- Money is double-entry through the COA; no exceptions.
- Outward-facing actions (email, payments, filings, publishing) need **owner approval** — agents prepare.
- Never contradict recorded facts silently; flag to owner and record in wiki.
- People data never leaves this private repo.

## Playbook

1. On company instantiation: fill Company Index via form; add thin `standing-preferences.md` and `current-priorities.md` here.
2. When the owner states a preference or priority in Telegram: update the relevant context note **and** ingest if durable (wiki/decisions).
3. When priorities complete or change: edit context; close or reassign tasks; don't leave stale “current” notes.
4. Weekly (Chief of Staff): ensure context “decisions needed” aligns with the weekly digest in `6. Reports/`.

## Guardrails specific to Context

- Context never overrides the Company Index on factual fields (name, EIN, ownership %, etc.).
- Context never authorizes outbound action by itself — owner go-ahead still required.
- Keep notes short; link to task ids (`TSK-…`), wiki pages, and index sections instead of pasting large data.
- Template companies leave preferences blank rather than inventing them.

## Handoffs

| When | To |
|---|---|
| Fact about the company solidified | Company Index (± form procedure) |
| Knowledge / decision solidified | llmwiki ingest |
| Work item discovered | `tasks.csv` backlog → `chief-of-staff` |
| Formal artifact | `7. Documents/` + register |
| Snapshot for the owner | `6. Reports/` |

## Related paths

- Company Index: `0. Admin/company-index.toml` / `company-index-form.md`
- Agents: `0. Admin/Agents/README.md`
- llmwiki schema: `0. Admin/llmwiki/CLAUDE.md`
- Chief of Staff: `0. Admin/Agents/roles/chief-of-staff.md`
- Reports: `6. Reports/central-brain-Reports.md`
