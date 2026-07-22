# Central Brain — Operations + Administration

**Folder:** `3. Operations + Administration/`  
**Status:** template (instantiate with company facts from the Company Index)  
**Last allocated from:** `0. Admin/` (Agents, Company Index, llmwiki, CRM pillar map)

This file is the operating brain for this pillar. Any session working processes, tools, vendors, or admin hygiene starts here.

---

## Purpose

Keep the machine running: processes, tools, vendors, documents, and the company's administrative hygiene. Process docs that the company does twice (or more) live here; the tools inventory lives in the Company Index; the document register lives in `9. Databases/documents.csv` with files in `7. Documents/`.

## Owns (CRM pillars)

| Column code | Name |
|---|---|
| `OPS` | Operations |
| `ADM` | Administration |

Tag related records with `OPS` and/or `ADM`.

## Owning agent role

**Operations Manager** — role file: `0. Admin/Agents/roles/operations-manager.md`

- **Mission:** Processes, tools, vendors, documents, administrative hygiene.
- **Cadence:** Weekly. Recurring tasks: document-register check, tools/accounts review.
- **Assignee name in tasks.csv:** `operations-manager`

## Company Index (read, never duplicate)

Source of truth: `0. Admin/company-index.toml`.

| Index section | Use in this pillar |
|---|---|
| `[tools].accounts` | Tool — purpose — **where credentials live** (never the secrets themselves) |
| `[contact]` | Business address, phone, email, website |
| `[identity]` | Legal/operating identity for admin filings context |
| `[online]` | Domains the company operates |

**Index-first for tools:** new tools get an index entry; dead ones get removed from the index first. Never store passwords, API keys, or account numbers — only pointers to where credentials live (e.g. password manager entry name).

## What lives in this folder

- Short process docs for anything the company does twice
- Vendor/admin checklists and runbooks (non-secret)
- Operational SOPs that agents and the owner follow

Do **not** store: secrets; primary document binaries (→ `7. Documents/`); people compensation detail (→ `4. People + HR/`); books (→ Finance + `transactions.csv`).

## Reads / writes

| Resource | Access |
|---|---|
| `0. Admin/company-index.toml` | Read tools & contact; propose index updates via index-first rule |
| This folder | Read/write process docs |
| `7. Documents/` + `9. Databases/documents.csv` | Ensure every important file has a register row |
| Records tagged `OPS`/`ADM` | Read/write as needed |
| `9. Databases/tasks.csv` | Tasks for `operations-manager` |
| `0. Admin/llmwiki/` | Ingest operational learnings |
| `0. Admin/Agents/worklog.md` | Append per run |

## Playbook (from Operations Manager role)

1. Every important file in `7. Documents/` has a row in `documents.csv` with pillar tags and related ids; fix strays.
2. Keep the Company Index `[tools]` section true to reality — new tools get an entry, dead ones get removed (index-first).
3. Write down any process the company does twice as a short doc in this folder, then encode it as a recurring task.
4. Weekly: document-register check; tools/accounts review.
5. Worklog + llmwiki ingest + commit/push after runs.

## Agent run loop (shared)

1. Read this central brain, Operations Manager role, Company Index, open tasks.
2. Work within guardrails; validators pass.
3. Update tasks; backlog new work to `chief-of-staff`.
4. Ingest wiki; append worklog; commit and push.

## Guardrails (always)

- Shared guardrails in `0. Admin/Agents/README.md`.
- **New tool signups or cancellations are owner decisions.**
- Never write secrets into the index, this folder, or any repo file.
- Validators are law after every change.

## Handoffs

| When | To |
|---|---|
| Document upload / legal filing binary | `7. Documents/` + documents register (`DOC-…`) |
| Financial admin (bills, bank nicknames) | Bookkeeper / index `[finance]` (nicknames only) |
| People process (onboarding SOPs yes; comp decisions no) | People Ops for people-specific docs |
| Cross-pillar process rot | Chief of Staff triage |

## Related paths

- Role: `0. Admin/Agents/roles/operations-manager.md`
- Company Index form: `0. Admin/company-index-form.md`
- Documents brain: `7. Documents/central-brain-Documents.md`
- Agents charter: `0. Admin/Agents/README.md`
