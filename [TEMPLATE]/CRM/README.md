# CRM

A pillar-driven CRM over this company folder. **The folder is the CRM** — the app is a synced view: the six CSVs in `9. Databases/` (including the `tasks.csv` work queue shared with the agent roles in `0. Admin/Agents/`) stay the single source of records, `0. Admin/company-index.toml` stays the single source of company facts, and files live in `7. Documents/`. Nothing is duplicated into a separate store.

## The five pillars and ten columns

The CRM's behavior is dictated by five pillars, each split into its two related columns:

| Pillar | Column 1 | Column 2 |
|---|---|---|
| Products + Services | `PRO` Products | `SVC` Services |
| Sales + Marketing | `SAL` Sales | `MKT` Marketing |
| Operations + Administration | `OPS` Operations | `ADM` Administration |
| People + HR | `PPL` People | `HR` HR |
| Finance + Legal | `FIN` Finance | `LEG` Legal |

**The glue:** every record in every database carries a `pillars` field — `;`-separated column codes (e.g. `SAL;FIN`). That tag is what interlinks the five databases to the pillars: a deal tagged `SAL` appears in the Sales column, its journal entry tagged `FIN` appears in Finance, and the id references between them (`related_contact_ids`, `related_deal_id`, `related_ids`) are rendered as chips you can follow in either direction. When two records reference each other, tag each with the column(s) the relationship belongs to. `validate.py` rejects unknown codes.

Each pillar view also pulls its relevant facts from the **company index** — e.g. Finance + Legal shows entity type, jurisdiction, tax ID, base currency and fiscal year end; People + HR shows the principal and key people; Sales + Marketing shows brand, domains, and socials. Those facts are never copied into the databases; they render live from `company-index.toml`.

## Sync

- **From the databases:** the app reads all five CSVs + the chart of accounts + the company index through `GET /api/state` on every load and after every write.
- **To the databases:** creating or editing a record writes straight back to the CSV, with server-side ids (`ACT/CON/DEA/DOC/TXN-NNNN`) and `created`/`updated` stamps. Every write runs `9. Databases/validate.py`; an invalid write — unbalanced journal entry, non-COA account, unknown pillar code — is rolled back and shown as an error. The new-transaction form is a journal-entry builder: account picker fed by the chart of accounts, live debit/credit balance meter.
- **Uploads:** the upload button saves the file into `7. Documents/` and registers it as a row in `documents.csv` (title, type, path, related ids, pillar tags) in one step.

Edits made outside the app (by Claude in a session, or by hand) appear on next load — the CSVs are the truth, so there is nothing to migrate or reconcile. Commit and push after working sessions as usual; CI re-validates everything.

## Running it

```
python3 CRM/server.py          # from the company folder — http://localhost:8899
```

Stdlib-only (Python 3.11+), one process, no build step, no dependencies.

## Installing as an app (PWA)

The interface is a Progressive Web App — monochrome liquid glass, responsive from phone (bottom pillar bar) through tablet (two glass columns) to desktop:

- **Desktop (Chrome/Edge):** open the URL, click **Install** in the header (or the address-bar install icon).
- **Android:** open in Chrome → menu → *Add to Home screen*.
- **iPhone/iPad:** open in Safari → Share → *Add to Home Screen*.

PWA install requires a secure context. `http://localhost` qualifies, so installing on the machine running the server always works. To install on a phone or tablet, expose the server over HTTPS — e.g. Tailscale Serve, `cloudflared tunnel`, or any host — and open that URL on the device. The app shell caches for offline; live data needs the server.
