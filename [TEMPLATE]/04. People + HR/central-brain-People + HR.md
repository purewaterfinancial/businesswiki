# Central Brain — People + HR

**Folder:** `4. People + HR/`  
**Status:** template (instantiate with company facts from the Company Index)  
**Last allocated from:** `0. Admin/` (Agents, Company Index, llmwiki, CRM pillar map)

This file is the operating brain for this pillar. Any session working people, agreements, reviews, or HR logistics starts here.

---

## Purpose

Track the humans: who they are, what they're owed, what's been agreed, and what's coming up (reviews, renewals, birthdays that matter). Key people live in the Company Index first; day-to-day detail lives here and as tagged contacts.

## Owns (CRM pillars)

| Column code | Name |
|---|---|
| `PPL` | People |
| `HR` | HR |

Tag related records with `PPL` and/or `HR`.

## Owning agent role

**People Ops** — role file: `0. Admin/Agents/roles/people-ops.md`

- **Mission:** Track people, agreements, obligations, and upcoming people events.
- **Cadence:** Weekly, or when people join/leave/change terms.
- **Assignee name in tasks.csv:** `people-ops`

## Company Index (read, never duplicate)

Source of truth: `0. Admin/company-index.toml`.

| Index section | Use in this pillar |
|---|---|
| `[[people]]` | Key people (name — role — email) — **source of truth for roster** |
| `[ownership].principal` | Principal / owner contact |
| `[ownership]` | Ownership context for principals |

CRM People + HR views pull principal and key people live from the index. Day-to-day detail (agreements notes, review dates, comp notes) lives in this folder and in `contacts.csv` (types such as team / advisor / candidate) — not as duplicated roster facts that diverge from the index.

**Index-first:** when someone joins/leaves the key roster, update `[[people]]` first, then contacts and this folder.

## What lives in this folder

- People profiles and role notes (non-public)
- Review schedules, onboarding/offboarding checklists
- Comp notes and agreement summaries (sensitive — repo-private only)
- Recurring date trackers that feed tasks (reviews, renewals, anniversaries)

Do **not** store: secrets as free-floating credentials; original signed contracts without also registering them in `7. Documents/` + `documents.csv`.

## Reads / writes

| Resource | Access |
|---|---|
| `0. Admin/company-index.toml` | Read `[[people]]` / principal; update index-first on roster change |
| This folder | Read/write people docs |
| `9. Databases/contacts.csv`, `activities.csv` | Contacts type team/advisor/candidate; activities tagged `PPL`/`HR` |
| `7. Documents/` | Agreements/contracts tagged `PPL;LEG`, linked to contact id |
| `9. Databases/tasks.csv` | Tasks for `people-ops`; recurring reviews/renewals |
| `0. Admin/llmwiki/` | Ingest non-sensitive structural learnings (prefer care with PII) |
| `0. Admin/Agents/worklog.md` | Append per run |

## Playbook (from People Ops role)

1. Key people live in the Company Index first; day-to-day detail lives here and as tagged contacts.
2. Agreements and contracts are uploaded to `7. Documents` tagged `PPL;LEG` and linked to the person's contact id.
3. Recurring dates (reviews, renewals, anniversaries) become recurring tasks.
4. Worklog + appropriate wiki ingest + commit/push after runs.

## Agent run loop (shared)

1. Read this central brain, People Ops role, Company Index, open tasks.
2. Work within guardrails.
3. Update tasks; new work → `chief-of-staff` backlog.
4. Ingest carefully; append worklog; commit and push.

## Guardrails (always)

- Shared guardrails in `0. Admin/Agents/README.md`.
- **Compensation and hiring/termination are owner decisions** — this role prepares and records, never decides.
- **People data is the most confidential thing in this repo — it never leaves it.**
- Never invent people facts; never email or publish people data autonomously.

## Handoffs

| When | To |
|---|---|
| Signed agreement / ID doc | `7. Documents/` + register, tags `PPL;LEG` |
| Payroll / contractor payment | Bookkeeper (`FIN`) via task — owner executes payment |
| Vendor that is not a person relationship | Operations Manager |
| Public-facing bio or team page | Owner approval before any outbound publish |

## Related paths

- Role: `0. Admin/Agents/roles/people-ops.md`
- Company Index form § People: `0. Admin/company-index-form.md`
- Documents brain: `7. Documents/central-brain-Documents.md`
- Agents charter: `0. Admin/Agents/README.md`
