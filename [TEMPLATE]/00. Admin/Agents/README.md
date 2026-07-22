# Agents — the company's AI workforce

Concepts adapted from [alook](https://github.com/alookai/alook) (agents as a role-based team with a shared task board, compounding memory, and full traceability) — translated into this repo's file conventions instead of a separate platform. The "agents" here are Claude sessions: Telegram conversations, scheduled/headless runs on the VPS, or Claude Code on the server. A role file tells any session how to act that part.

## How it works

- **Roles** (`roles/*.md`) — each defines a mission, the pillar columns it owns, what it reads and writes, its cadence, and its guardrails. One role per pillar plus a chief of staff who triages. An agent run starts by reading its role file, the Company Index, and its open tasks.
- **The task board** (`../../9. Databases/tasks.csv`) — the shared kanban gluing humans and agents together. Statuses: `backlog → todo → doing → waiting → done` (or `dropped`). `assignee` is a role name (or `owner` for Vivek). `recurrence` (`daily`, `weekly`, `monthly`, `weekly:mon`, …) encodes recurring work: when a recurring task is completed, the finishing agent immediately creates the next occurrence with a fresh `due`. Tasks carry `pillars` tags and `related_ids`, so they appear in the CRM's pillar columns interlinked with the records they touch.
- **Memory that compounds** — every run ends with: durable learnings ingested into this company's `llmwiki/` (per its schema), and task statuses updated. Knowledge lives in the wiki, work state lives in tasks.csv, never in a chat transcript.
- **Traceability** (`worklog.md`) — append-only audit trail. Every agent run appends one line: date, role, task ids touched, one-line summary. Combined with git history (every change is a commit) and the wiki log, every decision is reconstructable.

## The loop of an agent run

1. Read your role file, `company-index.toml`, and your open tasks (`tasks.csv` where assignee = you, status in todo/doing/waiting).
2. Do the work, respecting the guardrails (all validators must pass; never invent facts; ask the owner when ambiguous).
3. Update task statuses; spawn next occurrences for completed recurring tasks; add newly discovered work to `backlog` assigned to `chief-of-staff`.
4. Ingest learnings into the llmwiki. Append one line to `worklog.md`.
5. Commit and push.

## Guardrails (all roles, always)

- Validators are law: `9. Databases/validate.py`, `0. Admin/validate_company_index.py`, and the llmwiki lint must pass after every change.
- Money is double-entry through the chart of accounts; no exceptions, no new accounts without an owner-visible note.
- Anything outward-facing (emails, payments, filings, publishing) needs the owner's explicit go-ahead — agents prepare, the owner approves.
- Never contradict recorded facts silently; flag conflicts to the owner and record them in the wiki.
