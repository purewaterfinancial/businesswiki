# 10. Dashboard — client financial dashboard template

One architecture, stamped per client:
**QBO → (nightly GitHub Action) → Airtable → Next.js on Vercel**, Slack SSO, Basic Principle house skin.

| File | Purpose |
|---|---|
| `dashboard-variables.toml` | **The single variables file.** Everything client-specific lives here (no secrets — locations only). |
| `apply_dashboard_template.py` | Stamps a new client repo from the reference implementation using the toml. |
| `SETUP.md` | Phase-by-phase runbook (Airtable, GitHub, Vercel, Intuit OAuth, CoA mapping, first sync) + field-tested traps. |

Reference implementation: Cartel Hair Studio (`/Users/viveklaungani/Desktop/Cartel Hair Studio LLC`,
repo `purewaterfinancial/cartel-hair-studio-llc`). The template stamps FROM that repo —
improvements land there once and every future client inherits them.

Quick start: fill the toml → `python3 apply_dashboard_template.py` → follow SETUP.md.
