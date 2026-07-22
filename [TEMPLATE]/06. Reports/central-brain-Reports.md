# Central Brain — Reports

**Folder:** `6. Reports/`  
**Status:** template  
**Last allocated from:** `0. Admin/` (Agents roles: Chief of Staff, Bookkeeper; Company Index; Databases)

This file is the operating brain for management and owner-facing reports. Reports are **outputs** compiled from the Company Index, databases, and pillar folders — they do not become a second source of company facts.

---

## Purpose

Produce dated, readable snapshots the owner can act on: board hygiene digests, cash/P&L views, and other recurring summaries. Agents prepare; the owner decides.

## Pillar tagging

Reports are cross-pillar. When a report is also registered in `documents.csv` (optional for formal archives), tag with the pillars it covers (e.g. `FIN` for monthly finance, or multiple codes). Working report files may live only in this folder with a clear filename date.

## Owning / contributing roles

| Role | Contribution | Source role file |
|---|---|---|
| **Chief of Staff** | Owner's **weekly digest**: open by pillar, overdue, decisions needed | `0. Admin/Agents/roles/chief-of-staff.md` |
| **Bookkeeper** | **Monthly** cash summary and P&L snapshot; flag items the owner should see | `0. Admin/Agents/roles/bookkeeper.md` |
| Other roles | Ad-hoc analyses when tasked (always cite data sources) | respective role files |

Chief of Staff assignee: `chief-of-staff`. Bookkeeper: `bookkeeper`.

## Company Index (read, never duplicate)

Pull labels and finance settings from `0. Admin/company-index.toml` when compiling:

- `[identity].name` — report headers
- `[finance].base_currency`, `fiscal_year_end`, `accounting_basis` — finance report framing
- `[ownership].principal` — who the digest is for

Do not hardcode company name/currency/fiscal year in report bodies as if they were independent facts; prefer index values so renames and setting changes stay consistent.

## What lives in this folder

- Weekly digests (Chief of Staff)
- Monthly cash summary / P&L snapshots (Bookkeeper)
- Other dated reports (`YYYY-MM-DD-short-slug.md` recommended)

Suggested naming:

```
YYYY-MM-DD-weekly-digest.md
YYYY-MM-DD-monthly-cash-pnl.md
```

Do **not** store: raw ledgers (those are CSVs); secrets; the only copy of a decision (also ingest decisions into llmwiki when durable).

## Reads / writes

| Resource | Access |
|---|---|
| `0. Admin/company-index.toml` | Read for headers and finance settings |
| `9. Databases/*` | Read for digests and financial snapshots |
| Pillar folders `1.`–`5.` | Read context as needed |
| This folder | Write report files |
| `0. Admin/llmwiki/` | Ingest durable findings from reports when they are knowledge, not just snapshots |
| `0. Admin/Agents/worklog.md` | Append when an agent run produces reports |
| `9. Databases/tasks.csv` | Recurring weekly digest / monthly close tasks |

## Playbook

### Weekly digest (Chief of Staff)

1. Board triage first: route `backlog`, chase `waiting` > 1 week, spawn missing recurrences.
2. Compile into this folder: open work by pillar, overdue items, decisions needed from the owner.
3. Never mark another role's task `done` — only its assignee or the owner does that.

### Monthly finance snapshot (Bookkeeper)

1. After weekly reconciliations are current, produce cash summary + P&L snapshot here.
2. Source figures only from validated `transactions.csv` + COA (run `validate.py` first).
3. Flag anomalies for the owner; do not execute payments.

### All reports

- Date the file; state period covered and data sources.
- Prefer facts already in index/databases/wiki over memory from chat.
- After delivery: update the producing task; worklog; commit and push.

## Guardrails (always)

- Shared guardrails in `0. Admin/Agents/README.md`.
- Reports never invent balances, pipeline totals, or legal status.
- Money figures must tie to double-entry books when financial.
- Outward-facing publication of reports needs owner approval.
- Validators must pass before trusting financial inputs.

## Handoffs

| When | To |
|---|---|
| Digest surfaces a stuck deal | Pipeline Manager task |
| Digest surfaces missing docs | Operations Manager / document-register check |
| Finance anomaly | Bookkeeper task + owner flag |
| Decision made from a report | Ingest into llmwiki `decisions/` (and raw source) |

## Related paths

- Chief of Staff: `0. Admin/Agents/roles/chief-of-staff.md`
- Bookkeeper: `0. Admin/Agents/roles/bookkeeper.md`
- Finance brain: `5. Finance + Legal/central-brain-Finance + Legal.md`
- Databases: `9. Databases/README.md`
