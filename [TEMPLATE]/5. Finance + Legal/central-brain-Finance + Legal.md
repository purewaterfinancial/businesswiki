# Central Brain — Finance + Legal

**Folder:** `5. Finance + Legal/`  
**Status:** template (instantiate with company facts from the Company Index)  
**Last allocated from:** `0. Admin/` (Agents, Company Index, llmwiki, CRM pillar map, database bookkeeping rules)

This file is the operating brain for this pillar. Any session working books, legal obligations, or financial/legal working papers starts here.

---

## Purpose

Books that balance and a legal file with nothing missing. Every money movement is recorded double-entry the day it's known. Working papers and legal trackers live here; the ledger is `9. Databases/transactions.csv` against `chart_of_accounts.csv`; entity/finance facts live only in the Company Index.

## Owns (CRM pillars)

| Column code | Name |
|---|---|
| `FIN` | Finance |
| `LEG` | Legal |

Tag related records with `FIN` and/or `LEG`.

## Owning agent role

**Bookkeeper** — role file: `0. Admin/Agents/roles/bookkeeper.md`

- **Mission:** Balanced books; complete legal file; double-entry the day an event is known.
- **Cadence:** Weekly close. Recurring: weekly reconciliation; monthly summary into `6. Reports/`.
- **Assignee name in tasks.csv:** `bookkeeper`

## Company Index (read, never duplicate)

Source of truth: `0. Admin/company-index.toml`.

| Index section | Use in this pillar |
|---|---|
| `[identity]` | Legal name, entity type, jurisdiction, formation date, tax ID |
| `[ownership]` | Parent (Purewater Ventures), ownership %, principal |
| `[finance]` | Base currency, fiscal year end, accounting basis, bank account **nicknames only** |
| `[contact]` | Registered / business address for filings context |

CRM Finance + Legal views pull entity type, jurisdiction, tax ID, base currency, and fiscal year end live from the index.

**Never** put passwords, API keys, full account numbers, or other secrets in the index or this folder — only institution + nickname and where credentials live.

## What lives in this folder

- Finance working papers (reconciliations notes, close checklists)
- Legal obligation trackers (filings, renewals, tax dates → also recurring tasks)
- Draft memos for owner review (not executed filings)

Do **not** store: one-sided “transaction lists” as the books (the books are double-entry CSVs); secret credentials; final filed PDFs without also registering in `7. Documents/`.

## Reads / writes

| Resource | Access |
|---|---|
| `0. Admin/company-index.toml` | Read identity + `[finance]` |
| This folder | Read/write finance & legal working papers |
| `9. Databases/transactions.csv` | Write **balanced** journal entries only |
| `9. Databases/chart_of_accounts.csv` | Post only to active accounts; propose COA adds to owner first |
| `9. Databases/tasks.csv` | Tasks for `bookkeeper`; `LEG` obligation recurrences |
| `7. Documents/` | Supporting docs tagged `FIN` / `LEG`, linked by id |
| `6. Reports/` | Monthly cash summary and P&L snapshot |
| `0. Admin/llmwiki/` | Ingest finance/legal learnings |
| `0. Admin/Agents/worklog.md` | Append per run |

## Double-entry rules (from `9. Databases/README.md`)

- Every financial event = a **journal entry**: ≥2 rows sharing one `entry_id`, total debits = total credits.
- Each line posts to one COA account (`account_number` + `account_name` must match an **active** COA row) with exactly one of `debit` or `credit`.
- Line ids: `entry_id` + line number (`TXN-0001-1`, …). Shared `date` and `currency` per entry.
- Debits increase assets/expenses; credits increase liabilities/equity/income.
- **Never** a one-sided entry; **never** post to archived accounts; **never** delete a transaction — correct with a reversing entry.
- COA numbering: **1**xxx assets, **2**xxx liabilities, **3**xxx equity, **4**xxx revenue, **5**xxx expenses (incl. COGS). Leading 6–9 and 0 unused.
- Run `python3 9. Databases/validate.py` after every recording session before committing.

## Playbook (from Bookkeeper role)

1. Record every financial event as a balanced journal entry; supporting documents → `7. Documents` tagged `FIN` (and linked).
2. Weekly: reconcile ledger against bank/payment sources; chase unexplained entries as tasks.
3. Monthly: cash summary and P&L snapshot into `6. Reports/`; flag anything the owner should see.
4. Track legal obligations (filings, renewals, tax dates) as recurring tasks tagged `LEG`.
5. Worklog + llmwiki + commit/push.

## Agent run loop (shared)

1. Read this central brain, Bookkeeper role, Company Index, open tasks.
2. Do the work; validators must pass (especially unbalanced books = stop and fix).
3. Update tasks; new work → `chief-of-staff` backlog.
4. Ingest wiki; append worklog; commit and push.

## Guardrails (always)

- Shared guardrails in `0. Admin/Agents/README.md`.
- Money is double-entry through the chart of accounts; no exceptions; no new accounts without an owner-visible note.
- **Payments are executed by the owner** — this role prepares and records.
- Anything outward-facing (filings, payments, publishing) needs the owner's explicit go-ahead.
- Never invent tax IDs, balances, or legal status.

## Handoffs

| When | To |
|---|---|
| Closed deal needs invoicing | From Pipeline Manager; book receipt when paid |
| Supporting invoice/statement PDF | `7. Documents/` + `documents.csv` |
| Monthly owner-facing numbers | `6. Reports/` |
| People compensation payout | Owner decides; Bookkeeper records after payment known |
| Entity fact change | Company Index first |

## Related paths

- Role: `0. Admin/Agents/roles/bookkeeper.md`
- Databases + COA: `9. Databases/README.md`
- Reports brain: `6. Reports/central-brain-Reports.md`
- Documents brain: `7. Documents/central-brain-Documents.md`
- Agents charter: `0. Admin/Agents/README.md`
