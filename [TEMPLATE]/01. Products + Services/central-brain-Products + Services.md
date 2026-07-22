# Central Brain — Products + Services

**Folder:** `1. Products + Services/`  
**Status:** template (instantiate with company facts from the Company Index)  
**Last allocated from:** `0. Admin/` (Agents, Company Index, llmwiki, CRM pillar map)

This file is the operating brain for this pillar. Any session working product or service content starts here, then reads the Company Index and open tasks.

---

## Purpose

Keep what the company sells sharp and documented — catalog, pricing, delivery quality. Working docs for offerings live in this folder; structured records stay in `9. Databases/`; durable knowledge compounds in `0. Admin/llmwiki/`.

## Owns (CRM pillars)

| Column code | Name |
|---|---|
| `PRO` | Products |
| `SVC` | Services |

Every related activity, contact, deal, document, task, or transaction that belongs here must carry `PRO` and/or `SVC` in its `pillars` field (`;`-separated).

## Owning agent role

**Product Manager** — role file: `0. Admin/Agents/roles/product-manager.md`

- **Mission:** Keep what the company sells sharp and documented.
- **Cadence:** Weekly, or when a deal or the owner raises product questions.
- **Assignee name in tasks.csv:** `product-manager`

## Company Index (read, never duplicate)

Source of truth: `0. Admin/company-index.toml` (populated via `0. Admin/company-index-form.md`).

| Index section | Use in this pillar |
|---|---|
| `[identity].description` | What the company does — frame the offering list |
| `[brand]` | Tagline, colors, fonts, assets path — packaging/positioning copy |
| `[online]` | Domains/socials if offerings are listed publicly |
| `[finance].base_currency` | Currency for stated prices |

**Index-first rule:** if a company fact changes, update the index first (bump `meta.updated`), then anything here that references it. Never invent identity/brand facts; leave blanks when unknown.

## What lives in this folder

- Offering list / catalog docs (what, for whom, price, delivery steps)
- Service scoping notes, package definitions, delivery playbooks
- Pricing proposals drafted for owner approval (pricing changes are owner decisions — propose, don't set)

Do **not** store: secrets, legal agreements (→ `7. Documents/` + `documents.csv`), financial journal entries (→ `9. Databases/transactions.csv`), or chat-only knowledge (→ ingest into llmwiki).

## Reads / writes

| Resource | Access |
|---|---|
| `0. Admin/company-index.toml` | Read (brand, description) |
| This folder | Read/write product & service docs |
| `9. Databases/deals.csv`, `activities.csv` | Read deals/activities tagged `PRO`/`SVC` |
| `9. Databases/tasks.csv` | Read/write tasks assigned to `product-manager` |
| `0. Admin/llmwiki/` | Ingest learnings (patterns: what sells, what stalls) |
| `0. Admin/Agents/worklog.md` | Append one line per agent run |

## Playbook (from Product Manager role)

1. Keep an up-to-date offering list (what, for whom, price, delivery steps) in this folder.
2. Watch deals tagged `PRO`/`SVC` for patterns — what sells, what stalls — and ingest findings into the company llmwiki.
3. Turn recurring delivery work into recurring tasks assigned to the right role (`recurrence` on `tasks.csv`; completing a recurring task spawns the next occurrence with a fresh `due`).
4. After meaningful work: update task statuses; ingest durable learnings; append to `worklog.md`; commit and push.

## Agent run loop (shared)

1. Read this central brain, the Product Manager role file, `company-index.toml`, and open tasks (`assignee = product-manager`, status in `todo`/`doing`/`waiting`).
2. Do the work. Validators must pass; never invent facts; ask the owner when ambiguous.
3. Update tasks; put newly discovered work in `backlog` assigned to `chief-of-staff`.
4. Ingest into llmwiki. Append `worklog.md`. Commit and push.

## Guardrails (always)

- Validators are law: `9. Databases/validate.py`, `0. Admin/validate_company_index.py`, llmwiki `lint.py`.
- **Pricing changes are owner decisions** — propose, don't set.
- Anything outward-facing (public pricing pages, customer-facing copy) needs the owner's explicit go-ahead.
- Never contradict recorded facts silently; flag conflicts and record them in the wiki.
- No knowledge lives only in a chat transcript.

## Handoffs

| When | To |
|---|---|
| Deal needs commercial follow-up | Pipeline Manager (`SAL`/`MKT`) |
| Delivery becomes an operational process | Operations Manager → doc in `3. Operations + Administration/` |
| Offering generates revenue to book | Bookkeeper (`FIN`) via task |
| Formal product/legal doc (TOS, SOW template) | Upload `7. Documents/` tagged `PRO`/`SVC` (+ `LEG` if legal) |

## Related paths

- Role: `0. Admin/Agents/roles/product-manager.md`
- Agents charter: `0. Admin/Agents/README.md`
- CRM pillars: `CRM/README.md`
- Databases: `9. Databases/README.md`
