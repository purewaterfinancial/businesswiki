# Company Index Form

The simple way to populate `company-index.toml`. Answer the questions below — in this file directly, or just answer them in a Telegram conversation and Claude will do the rest.

**Procedure (Claude executes this):**
1. Collect answers to the questions below — from this file if filled in, otherwise by asking the owner conversationally. Unanswered questions stay blank in the index; never invent values.
2. Transcribe the answers into `company-index.toml`, set `meta.status = "active"`, and stamp `meta.created`/`meta.updated`.
3. Run `python3 "0. Admin/validate_company_index.py"` — it must pass.
4. Ingest anything durable into this company's llmwiki, then commit and push.
5. When a fact changes later, update the index first (bump `meta.updated`), then anything that references it.

**Never write secrets** (passwords, API keys, account numbers) into the form or the index — note where they're stored instead.

---

## 1. Identity
- Company name:
- Legal name (if different):
- Entity type (LLC, C-Corp, …):
- Jurisdiction of formation:
- Formation date:
- Tax ID / EIN:
- What does the company do? (one paragraph):

## 2. Ownership
- Purewater Ventures ownership %:
- Other owners (name, %, role), if any:

## 3. Contact
- Business address:
- Phone:
- Email:
- Website:

## 4. People
- Key people (name — role — email), one per line:

## 5. Brand
- Tagline:
- Brand colors (hex):
- Fonts:

## 6. Online presence
- Domains owned:
- Social accounts (platform: handle):

## 7. Finance
- Base currency:
- Fiscal year end:
- Accounting basis (cash / accrual):
- Bank accounts (institution + nickname only):

## 8. Tools & accounts
- Tools/services used (tool — purpose — where credentials live):
