#!/usr/bin/env python3
"""Validate the company databases in this folder.

Checks:
  1. All CSVs exist with exactly the expected header columns.
  2. chart_of_accounts.csv is internally consistent: unique account
     numbers and names, valid type/normal_balance/status values, and
     the leading digit of each account_number matches its type
     (1 asset, 2 liability, 3 equity, 4 revenue, 5 expense; 6-9 and 0
     are unused).
  3. transactions.csv follows double-entry bookkeeping:
       - every row has an id, entry_id, date, and exactly one of
         debit/credit set, as a positive number;
       - every row's account_number + account_name exactly matches an
         active row in chart_of_accounts.csv;
       - every entry_id groups >= 2 lines sharing one date and currency;
       - per entry_id, total debits equal total credits.

Exits 0 when clean, 1 on any error. Stdlib only.
"""

import csv
import re
import sys
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path

HERE = Path(__file__).resolve().parent

HEADERS = {
    "activities.csv": [
        "id", "date", "type", "subject", "notes",
        "related_contact_ids", "related_deal_id", "owner", "status",
        "pillars",
    ],
    "contacts.csv": [
        "id", "name", "type", "email", "phone", "organization",
        "role", "tags", "notes", "created", "updated", "pillars",
    ],
    "deals.csv": [
        "id", "name", "stage", "value", "currency", "expected_close",
        "related_contact_ids", "owner", "notes", "created", "updated",
        "pillars",
    ],
    "documents.csv": [
        "id", "title", "type", "path", "date", "related_ids", "tags",
        "notes", "pillars",
    ],
    "transactions.csv": [
        "id", "entry_id", "date", "account_number", "account_name",
        "debit", "credit", "currency", "counterparty", "category",
        "related_deal_id", "notes", "pillars",
    ],
    "tasks.csv": [
        "id", "title", "status", "assignee", "due", "recurrence",
        "related_ids", "notes", "created", "updated", "pillars",
    ],
    "chart_of_accounts.csv": [
        "account_number", "account_name", "type", "normal_balance",
        "description", "status",
    ],
}

# CRM pillar columns: each of the five pillars splits into its two
# named columns. Records tag the column(s) they belong to in `pillars`,
# separated by ';'.
PILLAR_CODES = {
    "PRO", "SVC",   # Products + Services
    "SAL", "MKT",   # Sales + Marketing
    "OPS", "ADM",   # Operations + Administration
    "PPL", "HR",    # People + HR
    "FIN", "LEG",   # Finance + Legal
}

PREFIX_TYPES = {
    "1": "asset",
    "2": "liability",
    "3": "equity",
    "4": "revenue",
    "5": "expense",
}
ACCOUNT_TYPES = set(PREFIX_TYPES.values())

TASK_STATUSES = {"backlog", "todo", "doing", "waiting", "done", "dropped"}

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

errors = []


def err(msg):
    errors.append(msg)


def amount(value, where, column):
    if value == "":
        return None
    try:
        parsed = Decimal(value)
    except InvalidOperation:
        err(f"{where}: {column} is not a number: '{value}'")
        return None
    if parsed <= 0:
        err(f"{where}: {column} must be positive, got {value}")
        return None
    return parsed


def check_chart_of_accounts(rows):
    """Returns {account_number: (account_name, status)} for lookups."""
    accounts = {}
    names = set()
    for n, row in rows:
        where = f"chart_of_accounts.csv line {n}"
        number, name = row.get("account_number"), row.get("account_name")
        if not number or not name:
            err(f"{where}: missing account_number or account_name")
            continue
        if not number.isdigit():
            err(f"{where}: account_number must be numeric, got '{number}'")
        elif number[0] not in PREFIX_TYPES:
            err(f"{where}: account_number must start with 1-5 "
                f"(1 asset, 2 liability, 3 equity, 4 revenue, 5 expense); "
                f"6-9 and 0 are unused. Got '{number}'")
        elif row.get("type") in ACCOUNT_TYPES \
                and row["type"] != PREFIX_TYPES[number[0]]:
            err(f"{where}: account {number} must be type "
                f"'{PREFIX_TYPES[number[0]]}' by its leading digit, "
                f"got '{row['type']}'")
        if number in accounts:
            err(f"{where}: duplicate account_number {number}")
        if name in names:
            err(f"{where}: duplicate account_name '{name}'")
        if row.get("type") not in ACCOUNT_TYPES:
            err(f"{where}: type must be one of {sorted(ACCOUNT_TYPES)}, "
                f"got '{row.get('type')}'")
        if row.get("normal_balance") not in ("debit", "credit"):
            err(f"{where}: normal_balance must be debit or credit, "
                f"got '{row.get('normal_balance')}'")
        if row.get("status") not in ("active", "archived"):
            err(f"{where}: status must be active or archived, "
                f"got '{row.get('status')}'")
        accounts.setdefault(number, (name, row.get("status")))
        names.add(name)
    return accounts


def check_transactions(rows, accounts):
    entries = defaultdict(list)
    for n, row in rows:
        where = f"transactions.csv line {n} ({row.get('id') or 'no id'})"
        for field in ("id", "entry_id", "date"):
            if not row.get(field):
                err(f"{where}: missing {field}")
        if row.get("date") and not DATE_RE.match(row["date"]):
            err(f"{where}: date must be YYYY-MM-DD, got '{row['date']}'")

        number, name = row.get("account_number"), row.get("account_name")
        if not number or not name:
            err(f"{where}: missing account_number or account_name")
        elif number not in accounts:
            err(f"{where}: account {number} is not in the chart of accounts")
        else:
            coa_name, status = accounts[number]
            if name != coa_name:
                err(f"{where}: account_name '{name}' does not match "
                    f"COA name '{coa_name}' for account {number}")
            if status != "active":
                err(f"{where}: account {number} '{coa_name}' is {status}; "
                    f"only active accounts accept postings")
        debit = amount(row.get("debit", ""), where, "debit")
        credit = amount(row.get("credit", ""), where, "credit")
        if (debit is None) == (credit is None):
            err(f"{where}: exactly one of debit/credit must be set")
        if row.get("entry_id"):
            entries[row["entry_id"]].append((row, debit, credit))

    for entry_id, lines in entries.items():
        where = f"transactions.csv entry {entry_id}"
        if len(lines) < 2:
            err(f"{where}: double entry needs >= 2 lines, has {len(lines)}")
        for field in ("date", "currency"):
            if len({row[field] for row, _, _ in lines}) > 1:
                err(f"{where}: all lines must share one {field}")
        debits = sum(d for _, d, _ in lines if d is not None)
        credits = sum(c for _, _, c in lines if c is not None)
        if debits != credits:
            err(f"{where}: unbalanced — debits {debits} != credits {credits}")


def read_rows(name):
    path = HERE / name
    if not path.is_file():
        err(f"missing {name}")
        return None
    with path.open(newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != HEADERS[name]:
            err(f"{name}: header mismatch\n"
                f"    expected: {','.join(HEADERS[name])}\n"
                f"    found:    {','.join(reader.fieldnames or [])}")
            return None
        return [(n, row) for n, row in enumerate(reader, start=2)]


def check_tasks(rows):
    for n, row in rows:
        where = f"tasks.csv line {n} ({row.get('id') or 'no id'})"
        if not row.get("title"):
            err(f"{where}: missing title")
        if row.get("status") not in TASK_STATUSES:
            err(f"{where}: status must be one of "
                f"{'/'.join(sorted(TASK_STATUSES))}, got '{row.get('status')}'")
        if row.get("due") and not DATE_RE.match(row["due"]):
            err(f"{where}: due must be YYYY-MM-DD, got '{row['due']}'")


def check_pillars(name, rows):
    for n, row in rows:
        value = row.get("pillars", "")
        if not value:
            continue
        for code in value.split(";"):
            if code not in PILLAR_CODES:
                err(f"{name} line {n} ({row.get('id') or 'no id'}): "
                    f"unknown pillar column code '{code}' "
                    f"(allowed: {';'.join(sorted(PILLAR_CODES))})")


def main():
    tables = {name: read_rows(name) for name in HEADERS}
    accounts = {}
    if tables["chart_of_accounts.csv"] is not None:
        accounts = check_chart_of_accounts(tables["chart_of_accounts.csv"])
    if tables["transactions.csv"] is not None:
        check_transactions(tables["transactions.csv"], accounts)
    if tables["tasks.csv"] is not None:
        check_tasks(tables["tasks.csv"])
    for name, rows in tables.items():
        if rows is not None and name != "chart_of_accounts.csv":
            check_pillars(name, rows)

    if errors:
        print(f"databases validate: {len(errors)} error(s)")
        for e in errors:
            print(f"  ERROR {e}")
        sys.exit(1)
    print("databases validate: OK")


if __name__ == "__main__":
    main()
