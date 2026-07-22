# Central Brain — Documents

**Folder:** `7. Documents/`  
**Status:** template  
**Last allocated from:** `0. Admin/` (Agents, CRM upload path, Databases `documents.csv`)

This file is the operating brain for the company's document vault. **Files live here; metadata lives in `9. Databases/documents.csv`.** The CRM upload flow writes both in one step.

---

## Purpose

Store important binary and file artifacts (contracts, invoices, filings, decks, IDs) with a complete register so nothing is an orphan. This folder is not a dumping ground without registry rows.

## Pillar tagging

Documents are cross-cutting. Every `documents.csv` row must have `pillars` codes for the column(s) the file belongs to:

| Codes | Typical use |
|---|---|
| `PRO` / `SVC` | Product sheets, SOW templates, service menus |
| `SAL` / `MKT` | Proposals, closed-won paperwork, campaign assets |
| `OPS` / `ADM` | Policies, vendor agreements, admin certificates |
| `PPL` / `HR` | Employment/contractor agreements, HR forms |
| `FIN` / `LEG` | Invoices, bank statements, filings, legal contracts |

Multi-tag when needed (e.g. closed deal contract: `SAL;LEG`; employment agreement: `PPL;LEG`; invoice PDF: `FIN`).

## Owning / contributing roles

| Role | Responsibility | Source |
|---|---|---|
| **Operations Manager** | Register hygiene: every important file has a row; fix strays; recurring document-register check | `operations-manager.md` |
| **Pipeline Manager** | After close: upload paperwork tagged `SAL;LEG` | `pipeline-manager.md` |
| **People Ops** | Agreements tagged `PPL;LEG`, linked to contact id | `people-ops.md` |
| **Bookkeeper** | Supporting finance/legal docs tagged `FIN` / `LEG` | `bookkeeper.md` |
| **CRM upload** | App saves file here + creates `DOC-…` row | `CRM/README.md`, `CRM/server.py` |

## Company Index

Do not put document contents into the index. The index may note **where credentials live**; the actual credential files (if any must exist) should still never contain secrets in git if avoidable — prefer password manager pointers only.

Identity/legal names for filenames and titles should match `0. Admin/company-index.toml` when referring to the company.

## What lives in this folder

- Contracts, agreements, amendments
- Invoices, receipts, statements, filings
- Formal decks/PDFs worth retaining
- Anything the CRM upload button accepts

### Register rules (`documents.csv`)

From `9. Databases/README.md`:

- `id`: `DOC-0001` style — never reuse
- `title`, `type`, `path` (usually `7. Documents/<filename>`), `date`, `related_ids`, `tags`, `notes`, `pillars`
- Prefer status/notes over deleting history
- Cross-link people/deals/transactions via `related_ids` (`;`-separated ids)

### CRM upload path

Uploads land in this folder and register in `documents.csv` in one step (`CRM/server.py` → `7. Documents/`). Prefer that path or an equivalent agent flow that always creates the CSV row.

## Reads / writes

| Resource | Access |
|---|---|
| This folder | Store files |
| `9. Databases/documents.csv` | Mandatory register row per important file |
| Other databases | Link via `related_ids` / deal/contact ids |
| `9. Databases/tasks.csv` | Document-register check (Operations Manager, recurring) |
| `0. Admin/llmwiki/` | Ingest *knowledge extracted from* documents into raw+wiki — do not treat the PDF alone as wiki memory |
| `0. Admin/Agents/worklog.md` | When an agent run touches the vault |

## Playbook

1. **No orphans:** if a file is important, it has a `DOC-…` row with pillars and related ids.
2. **Weekly (Ops):** document-register check — files on disk vs CSV; fix strays.
3. **On close (Sales):** paperwork → upload + `SAL;LEG`.
4. **On agreement (People):** upload + `PPL;LEG` + contact id link.
5. **On money event (Finance):** supporting doc → `FIN` (and `LEG` if legal), link to entry/deal ids where known.
6. After bulk changes: `python3 9. Databases/validate.py`; commit and push.

## Guardrails (always)

- Shared guardrails in `0. Admin/Agents/README.md`.
- Never commit passwords or API keys inside documents if avoidable; prefer redaction + password manager.
- People documents are highly confidential — they never leave this private repo.
- Outward sharing/publishing of documents needs owner approval.
- Do not invent paths or register rows for files that do not exist.

## Handoffs

| When | To |
|---|---|
| Process that produces recurring paperwork | Ops process doc in `3. Operations + Administration/` + recurring task |
| Knowledge inside a document | llmwiki ingest (`raw/` immutable source note + wiki pages) |
| Report derived from docs | `6. Reports/` |
| Transaction support | Bookkeeper balances books; doc only supports |

## Related paths

- Operations Manager: `0. Admin/Agents/roles/operations-manager.md`
- Databases: `9. Databases/README.md` / `documents.csv`
- CRM: `CRM/README.md`
- Ops brain: `3. Operations + Administration/central-brain-Operations + Administration.md`
