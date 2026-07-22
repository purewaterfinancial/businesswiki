#!/usr/bin/env python3
"""Validate the Company Index (company-index.toml) in this folder.

Checks:
  1. The file exists and parses as TOML.
  2. All required sections and keys are present (values may be blank
     while status is "template"; an "active" index must at least have
     identity.name filled in with no placeholder).
  3. meta.status is "template" or "active"; dates, when set, are
     YYYY-MM-DD.

Exits 0 when clean, 1 on any error. Stdlib only (Python 3.11+).
"""

import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
INDEX = HERE / "company-index.toml"

REQUIRED = {
    "identity": ["name", "legal_name", "entity_type", "jurisdiction",
                 "formation_date", "tax_id", "description"],
    "ownership": ["parent", "ownership_pct", "principal"],
    "contact": ["address", "phone", "email", "website"],
    "brand": ["tagline", "colors", "fonts", "assets_path"],
    "online": ["domains", "social"],
    "finance": ["base_currency", "fiscal_year_end", "accounting_basis",
                "bank_accounts"],
    "tools": ["accounts"],
    "meta": ["status", "created", "updated"],
}

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

errors = []


def err(msg):
    errors.append(f"company-index.toml: {msg}")


def main():
    if not INDEX.is_file():
        errors.append("missing company-index.toml")
        report()
    try:
        with INDEX.open("rb") as f:
            data = tomllib.load(f)
    except tomllib.TOMLDecodeError as e:
        err(f"invalid TOML — {e}")
        report()

    for section, keys in REQUIRED.items():
        if section not in data:
            err(f"missing [{section}] section")
            continue
        for key in keys:
            if key not in data[section]:
                err(f"missing key {section}.{key}")

    if "people" not in data:
        err("missing [[people]] — keep at least one (blank) entry")

    meta = data.get("meta", {})
    status = meta.get("status")
    if status not in ("template", "active"):
        err(f"meta.status must be 'template' or 'active', got '{status}'")
    for key in ("created", "updated"):
        value = meta.get(key, "")
        if value and not DATE_RE.match(str(value)):
            err(f"meta.{key} must be YYYY-MM-DD, got '{value}'")

    if status == "active":
        name = data.get("identity", {}).get("name", "")
        if not name or "<" in name:
            err("an active index must have identity.name filled in "
                f"(got '{name}')")
        if not meta.get("created"):
            err("an active index must have meta.created set")

    report()


def report():
    if errors:
        print(f"company index validate: {len(errors)} error(s)")
        for e in errors:
            print(f"  ERROR {e}")
        sys.exit(1)
    print("company index validate: OK")
    sys.exit(0)


if __name__ == "__main__":
    main()
