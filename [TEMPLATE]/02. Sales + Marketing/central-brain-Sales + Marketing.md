# Central Brain — Sales + Marketing

**Folder:** `2. Sales + Marketing/`  
**Status:** template (instantiate with company facts from the Company Index)  
**Last allocated from:** `0. Admin/` (Agents, Company Index, llmwiki, CRM pillar map)

This file is the operating brain for this pillar. Any session working pipeline, outreach, or marketing surfaces starts here, then reads the Company Index and open tasks.

---

## Purpose

No deal goes cold and no lead is forgotten. Own the pipeline end to end and the marketing surfaces that feed it. Working docs (playbooks, campaign notes, outreach drafts) live here; pipeline records live in `9. Databases/`; company brand facts live only in the Company Index.

## Owns (CRM pillars)

| Column code | Name |
|---|---|
| `SAL` | Sales |
| `MKT` | Marketing |

Tag every related record with `SAL` and/or `MKT` in `pillars`.

## Owning agent role

**Pipeline Manager** — role file: `0. Admin/Agents/roles/pipeline-manager.md`

- **Mission:** Own the pipeline end to end and the marketing surfaces that feed it.
- **Cadence:** Every 2–3 days when there are open deals. Recurring task: pipeline review.
- **Assignee name in tasks.csv:** `pipeline-manager`

## Company Index (read, never duplicate)

Source of truth: `0. Admin/company-index.toml`.

| Index section | Use in this pillar |
|---|---|
| `[brand]` | Tagline, colors, fonts, assets — marketing copy and surfaces |
| `[online].domains` | Sites and landing destinations |
| `[online].social` | Social handles for outreach/presence |
| `[contact]` | Public-facing email/phone/website |
| `[identity].description` | Positioning baseline |

CRM Sales + Marketing views pull brand, domains, and socials live from the index — never copy those facts into CSVs or this folder.

## What lives in this folder

- Pipeline review notes and sales playbooks
- Marketing surface notes (channels, campaigns, messaging drafts)
- Outreach / follow-up **drafts** prepared for owner approval

Do **not** store: secrets/credentials; final executed contracts (→ `7. Documents/` tagged `SAL;LEG`); money movements (→ transactions); invent brand facts.

## Reads / writes

| Resource | Access |
|---|---|
| `0. Admin/company-index.toml` | Read (brand, domains, socials, contact) |
| This folder | Read/write sales & marketing working docs |
| `9. Databases/contacts.csv`, `deals.csv`, `activities.csv` | Read/write records tagged `SAL`/`MKT` |
| `9. Databases/tasks.csv` | Read/write tasks for `pipeline-manager` |
| `0. Admin/llmwiki/` | Ingest pipeline/marketing learnings |
| `0. Admin/Agents/worklog.md` | Append per agent run |

## Playbook (from Pipeline Manager role)

1. Every open deal has a next step recorded as an activity or task with a due date; flag any deal untouched for **14 days**.
2. Keep contact records current after every interaction; log interactions as activities tagged `SAL`.
3. Draft follow-ups and outreach for the owner to approve — **never send autonomously**.
4. After a deal closes: hand off to Bookkeeper (invoice/payment task tagged `FIN`) and file paperwork via a `7. Documents` upload tagged `SAL;LEG`.
5. Update tasks; ingest learnings; worklog; commit and push.

## Agent run loop (shared)

1. Read this central brain, the Pipeline Manager role, `company-index.toml`, and open tasks (`assignee = pipeline-manager`).
2. Do the work within guardrails.
3. Update task statuses; spawn next occurrences for completed recurring tasks; new work → `backlog` for `chief-of-staff`.
4. Ingest llmwiki; append worklog; commit and push.

## Guardrails (always)

- Shared guardrails in `0. Admin/Agents/README.md`.
- **All outbound communication is owner-approved before sending.**
- Validators must pass after every change.
- Never invent contact or deal facts; never silently contradict the index or wiki.

## Handoffs

| When | To |
|---|---|
| Deal closed / invoice needed | Bookkeeper — task tagged `FIN` |
| Contract / SOW signed | `7. Documents/` + `documents.csv` tagged `SAL;LEG` |
| Product packaging or pricing questions | Product Manager (`PRO`/`SVC`) |
| Delivery process after sale | Operations Manager (`OPS`/`ADM`) |

## Related paths

- Role: `0. Admin/Agents/roles/pipeline-manager.md`
- Agents charter: `0. Admin/Agents/README.md`
- CRM: `CRM/README.md`
- Databases: `9. Databases/README.md`
