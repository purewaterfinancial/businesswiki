# Client Dashboard — Setup Runbook

Stamps the Purewater client-dashboard architecture for a new business.
Reference implementation: **Cartel Hair Studio** (`github.com/purewaterfinancial/cartel-hair-studio-llc`,
live at cartel-hair-studio-llc.vercel.app).

```
QuickBooks Online ──(nightly GitHub Action · data-pipeline/qbo_sync.py)──▶ Airtable base
Airtable base ──(read per page load)──▶ Next.js app on Vercel  ·  Slack SSO  ·  Basic Principle skin
QBO OAuth bootstrap lives in the app itself at /admin/qbo
```

Total time with everything at hand: ~45–60 min. Phases 2 and 5 produce the two
values that can't exist beforehand (Airtable base id, QBO realm id + refresh token).

---

## Phase 0 — Variables
Fill `dashboard-variables.toml` ([client], [source], [github], [vercel], [auth], [periods] at minimum).
Leave `airtable.base_id` and `quickbooks.realm_id` blank for now.

## Phase 1 — Stamp the repo
```
python3 apply_dashboard_template.py            # add --dry-run to preview
cd "<dest_path>" && git init -b main && git add -A && git commit -m "init: <client> dashboard from template"
gh repo create purewaterfinancial/<repo> --private --source . --push   # or create on github.com and push
```

## Phase 2 — Airtable
1. Create an **empty base** in the Purewater workspace, named per `airtable.base_name`. Copy its id (`app…` from the URL).
2. Put the id in the toml AND replace `REPLACE_WITH_BASE_ID` in the stamped repo (2 files: `app/src/lib/<slug>.ts`, `data-pipeline/qbo_sync.py` — plus `data-pipeline/airtable_setup.py`).
3. Create/confirm the Airtable PAT: scopes `data.records:read`, `data.records:write`, `schema.bases:write`, scoped to this base. Record its location in the toml.
4. Create the schema: `cd data-pipeline && AIRTABLE_PAT=pat… python3 airtable_setup.py --schema`

## Phase 3 — GitHub secrets
Repo → Settings → Secrets and variables → Actions → **Repository secrets** (⚠ not "Environment secrets"):
`AIRTABLE_PAT_SYNC` (the PAT from Phase 2) · `QBO_CLIENT_ID` · `QBO_CLIENT_SECRET` (Intuit **production** keys) ·
`QBO_REFRESH_TOKEN` + `QBO_REALM_ID` (placeholder text for now — Phase 5 fills them) ·
`GH_PAT` (fine-grained, this repo only, permission **Secrets: read & write**; note its expiry in the toml).

## Phase 4 — Vercel
1. Import the GitHub repo as a new project (team `purewaterfinancials-projects`). Framework: Next.js, root `app/`.
2. Env vars (Production): `AUTH_SECRET` (generate), `AUTH_SLACK_ID`/`AUTH_SLACK_SECRET` (shared Book-of-Business Slack app), `AUTH_ALLOWED_DOMAINS`, `DATA_SOURCE=airtable`, `AIRTABLE_TOKEN` (same PAT), `QBO_CLIENT_ID`, `QBO_CLIENT_SECRET`.
3. Register the Slack redirect URI for this project: `https://<prod_url>/api/auth/callback/slack`.
4. In the **Intuit developer portal** (Purewater production app): add redirect URI `https://<prod_url>/api/qbo/callback`. ⚠ Production rejects localhost URIs — this is why OAuth runs through the deployed app.
5. Deploy. Optional: custom domain (CNAME) per the toml.

## Phase 5 — QBO OAuth bootstrap
1. Open `https://<prod_url>/admin/qbo` (Slack-signed-in) → **Connect QuickBooks**.
2. On Intuit's picker: select the **Purewater Financial firm first**, then the client company. (QBOA clients don't appear until the firm is selected.)
3. The success page prints `QBO_REFRESH_TOKEN` (≈40 chars, starts `RT1-`) and `QBO_REALM_ID`. Paste them into the GitHub secrets **immediately and exactly** — each new OAuth grant invalidates the previous token. Put the realm id in the toml too.

## Phase 6 — Chart of Accounts mapping (per-client, non-mechanical)
1. In the client's QBO: enable **account numbers** (needed for JE imports and stable mapping).
2. Export the CoA to CSV; point `coa.coa_export_csv` at it.
3. Have Claude regenerate `data-pipeline/coa_mapping.py` (+ `person_overrides.py` if people/payout tracking applies) from that CSV — classification, dashboard categories, clearing-account name hints, people-code map. Use the Cartel versions as the pattern.
4. Set `coa.clearing_account` — the app's cash card counts it as cash-in-transit (bank + clearing = true cash).

## Phase 7 — First sync + tie-out
1. Actions → "QBO → Airtable nightly sync" → **Run workflow**. Expect green in ~60s: "YTD period extended…", per-period P&L/BS/CF lines, "Refresh token rotated and saved".
2. **Tie-out (non-negotiable):** run a QBO P&L for the newest closed FY and confirm the dashboard/Airtable income, COGS, expenses, and NI match **to the penny**.
3. Check the dashboard: period label shows "YTD (through <today>)", cash card ≈ actual bank.
4. Set `meta.status = "active"` + dates in the toml. Record everything in the client's `0. Admin/company-index.toml` [tools].

---

## Known traps (all field-tested)
- **invalid_grant "Incorrect Token type or clientID"** → refresh token is sandbox-era, stale, or from different client keys. Redo Phase 5; never reuse an old token (rotation invalidates).
- **Airtable 401 AUTHENTICATION_REQUIRED in the sync** → token pasted into the wrong secret name. The workflow reads `AIRTABLE_PAT_SYNC`, the app reads `AIRTABLE_TOKEN` — they can hold the same value but both must exist.
- QBO Reports API returns **numeric account ids**, not your account numbers — `qbo_sync.py` parses codes from display names (`split_code_name`). Don't "fix" that.
- Upsert ids are `{period}-{code}` — stable by design. Never add positional indexes (duplicates every row on the next run).
- Parent accounts with their own activity arrive in the section **header** — handled in `flatten_report_rows`; totals must tie to the penny.
- The nightly run **rotates the Intuit refresh token and writes it back** via `gh secret set` (needs `GH_PAT`). Without it, syncs die in ~100 days.
- QBO report pages wedge under browser automation — use registers/CoA views or the API when inspecting balances.
- POS bank-feed deposits must post to the **clearing account**, never to income — set the bank rule on day one (the Cartel $344K lesson).
