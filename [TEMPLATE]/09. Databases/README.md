# Databases

Six CSV databases for the company, plus a chart of accounts as the reference table for bookkeeping. Claude maintains them; the human should never have to hand-edit a row.

Conventions:
- One CSV per database, header row always present, UTF-8.
- `id` is the primary key: a short prefix + zero-padded counter (`ACT-0001`, `CON-0001`, `DEA-0001`, `DOC-0001`, `TXN-0001`, `TSK-0001`). Never reuse an id.
- Dates are `YYYY-MM-DD`. Money amounts are plain numbers; currency lives in its own column.
- Cross-references between databases use ids (e.g. an activity's `related_contact_ids` holds `CON-…` values, separated by `;`).
- Deleting is exceptional — prefer a `status` change so history is preserved.
- Every table has a `pillars` column: `;`-separated CRM column codes tagging where the record belongs — `PRO`/`SVC` (Products + Services), `SAL`/`MKT` (Sales + Marketing), `OPS`/`ADM` (Operations + Administration), `PPL`/`HR` (People + HR), `FIN`/`LEG` (Finance + Legal). This tagging glues the databases to the CRM's five pillars (see `../CRM/README.md`); when records reference each other across databases, tag each side with the column(s) the relationship belongs to. The validator rejects unknown codes.

| File | Purpose |
|---|---|
| `activities.csv` | Interactions and tasks: calls, meetings, emails, to-dos. |
| `contacts.csv` | People and organizations the company deals with. |
| `deals.csv` | Sales/business opportunities and their pipeline stage. |
| `documents.csv` | Registry of important documents and where they live (usually `7. Documents/`). |
| `transactions.csv` | Money in and out, recorded as double-entry journal lines. |
| `tasks.csv` | The shared work queue (kanban) for the owner and the agent roles in `0. Admin/Agents/`. |
| `chart_of_accounts.csv` | The chart of accounts (COA): the only accounts transactions may post to. |

## Task rules for `tasks.csv`

- `status` is one of `backlog / todo / doing / waiting / done / dropped` (validated).
- `assignee` is a role name from `0. Admin/Agents/roles/` or `owner`.
- `recurrence` encodes repeating work (`daily`, `weekly`, `monthly`, `weekly:mon`, …): whoever completes a recurring task immediately creates the next occurrence with a fresh `due`.
- `related_ids` links the records the task touches; `pillars` places it on the CRM board.

## Chart of accounts

`chart_of_accounts.csv` defines every account: `account_number, account_name, type, normal_balance, description, status`.

- **Transactions may only post to accounts in the COA.** Every journal line's `account_number` + `account_name` must exactly match one `active` COA row. If the right account doesn't exist, add it to the COA first (a deliberate, separate step), then record the entry.
- Numbering: **1**xxx assets, **2**xxx liabilities, **3**xxx equity, **4**xxx revenue, **5**xxx expenses (including cost of goods sold). Leading digits 6, 7, 8, 9, and 0 are unused — do not create accounts there. The validator enforces that an account's leading digit matches its type.
- `type` is one of asset/liability/equity/revenue/expense; `normal_balance` is debit or credit.
- Never delete or renumber an account that has transactions — set `status` to `archived` instead. Archived accounts reject new postings but keep history valid.

## Double-entry rules for `transactions.csv`

Every financial event is a **journal entry**: two or more rows sharing one `entry_id`, where total debits equal total credits. Never record a one-sided transaction.

- Each row is one journal line: it posts to one COA account (`account_number` + `account_name`) with **exactly one** of `debit` or `credit` (a positive number; leave the other blank).
- Rows of one entry share the same `entry_id` (`TXN-0001`), `date`, and `currency`. Line `id`s are `entry_id` + line number (`TXN-0001-1`, `TXN-0001-2`, …).
- Per `entry_id`: at least two lines, and `sum(debit) == sum(credit)`.
- Debits increase assets and expenses; credits increase liabilities, equity, and income.

Example — a client pays a $1,000 invoice in cash:

```csv
TXN-0001-1,TXN-0001,2026-07-01,1000,Cash,1000,,USD,Client X,sales,,invoice 42 paid
TXN-0001-2,TXN-0001,2026-07-01,4000,Sales Revenue,,1000,USD,Client X,sales,,invoice 42 paid
```

**Enforcement:** `validate.py` in this folder checks headers of all CSVs, the COA's internal consistency, that every journal line posts to an active COA account, and every double-entry rule above; CI runs it on any push touching a `9. Databases` folder. Run `python3 validate.py` after every recording session, before committing. A red run means the books are out of balance — fix before anything else.
