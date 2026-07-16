#!/usr/bin/env python3
"""CRM server — serves the liquid-glass PWA and syncs it with the company
folder this CRM lives in.

- Reads/writes the five CSV databases in `9. Databases/` (they remain the
  source of truth; this server is just a synced view over them).
- Pulls `0. Admin/company-index.toml` so the UI can surface company facts.
- Uploads land in `7. Documents/` and are registered in documents.csv.
- Every write is checked with `9. Databases/validate.py`; an invalid write
  (unbalanced journal entry, non-COA account, unknown pillar code, …) is
  rolled back and rejected.

Run:  python3 server.py [port]      (default 8899, binds 127.0.0.1)
Then open http://localhost:8899 — installable as a PWA from there.

Stdlib only, Python 3.11+.
"""

import base64
import csv
import io
import json
import re
import subprocess
import sys
import tomllib
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

CRM = Path(__file__).resolve().parent
COMPANY = CRM.parent
APP = CRM / "app"
DB = COMPANY / "9. Databases"
DOCS = COMPANY / "7. Documents"
INDEX = COMPANY / "0. Admin" / "company-index.toml"
VALIDATOR = DB / "validate.py"

DATABASES = ["activities", "contacts", "deals", "documents", "transactions",
             "tasks"]
ID_PREFIX = {
    "activities": "ACT", "contacts": "CON", "deals": "DEA",
    "documents": "DOC", "transactions": "TXN", "tasks": "TSK",
}
STAMPED = {"contacts", "deals", "tasks"}  # tables with created/updated columns

PILLARS = [
    {"name": "Products + Services", "columns": [
        {"code": "PRO", "name": "Products"}, {"code": "SVC", "name": "Services"}]},
    {"name": "Sales + Marketing", "columns": [
        {"code": "SAL", "name": "Sales"}, {"code": "MKT", "name": "Marketing"}]},
    {"name": "Operations + Administration", "columns": [
        {"code": "OPS", "name": "Operations"}, {"code": "ADM", "name": "Administration"}]},
    {"name": "People + HR", "columns": [
        {"code": "PPL", "name": "People"}, {"code": "HR", "name": "HR"}]},
    {"name": "Finance + Legal", "columns": [
        {"code": "FIN", "name": "Finance"}, {"code": "LEG", "name": "Legal"}]},
]

MIME = {
    ".html": "text/html; charset=utf-8", ".js": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8", ".webmanifest": "application/manifest+json",
    ".png": "image/png", ".svg": "image/svg+xml", ".ico": "image/x-icon",
}


def csv_path(db):
    return DB / f"{db}.csv"


def read_table(db):
    with csv_path(db).open(newline="") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames or [], list(reader)


def write_table(db, header, rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=header)
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in header})
    csv_path(db).write_text(buf.getvalue())


def next_id(db, rows):
    prefix = ID_PREFIX[db]
    key = "entry_id" if db == "transactions" else "id"
    top = 0
    for row in rows:
        m = re.match(rf"^{prefix}-(\d+)", row.get(key, ""))
        if m:
            top = max(top, int(m.group(1)))
    return f"{prefix}-{top + 1:04d}"


def run_validator():
    result = subprocess.run(
        [sys.executable, str(VALIDATOR)], capture_output=True, text=True)
    return result.returncode == 0, result.stdout + result.stderr


def validated_write(db, header, rows):
    """Write rows; roll back and raise ValueError if validation fails."""
    backup = csv_path(db).read_text()
    write_table(db, header, rows)
    ok, output = run_validator()
    if not ok:
        csv_path(db).write_text(backup)
        raise ValueError(output.strip())


def load_state():
    with INDEX.open("rb") as f:
        company = tomllib.load(f)
    databases = {}
    for db in DATABASES:
        _, rows = read_table(db)
        databases[db] = rows
    _, coa = read_table("chart_of_accounts") if (DB / "chart_of_accounts.csv").is_file() else ([], [])
    return {"company": company, "databases": databases,
            "chart_of_accounts": coa, "pillars": PILLARS}


def create_record(db, record):
    header, rows = read_table(db)
    today = date.today().isoformat()
    if db == "transactions":
        entry_id = next_id(db, rows)
        lines = record.pop("lines", [])
        shared = {k: record.get(k, "") for k in
                  ("date", "currency", "counterparty", "category",
                   "related_deal_id", "notes", "pillars")}
        new_rows = []
        for i, line in enumerate(lines, start=1):
            new_rows.append({**shared, **{
                "id": f"{entry_id}-{i}", "entry_id": entry_id,
                "account_number": line.get("account_number", ""),
                "account_name": line.get("account_name", ""),
                "debit": line.get("debit", ""), "credit": line.get("credit", ""),
            }})
        validated_write(db, header, rows + new_rows)
        return entry_id
    record = {k: v for k, v in record.items() if k in header}
    record["id"] = next_id(db, rows)
    if db in STAMPED:
        record.setdefault("created", today)
        record["updated"] = today
    validated_write(db, header, rows + [record])
    return record["id"]


def update_record(db, record_id, changes):
    header, rows = read_table(db)
    hit = False
    for row in rows:
        if row.get("id") == record_id:
            for k, v in changes.items():
                if k in header and k != "id":
                    row[k] = v
            if db in STAMPED:
                row["updated"] = date.today().isoformat()
            hit = True
    if not hit:
        raise ValueError(f"no record {record_id} in {db}")
    validated_write(db, header, rows)
    return record_id


def safe_filename(name):
    name = re.sub(r"[^\w.\- ]", "_", Path(name).name).strip() or "upload"
    target, stem, suffix, n = DOCS / name, Path(name).stem, Path(name).suffix, 1
    while target.exists():
        target = DOCS / f"{stem}-{n}{suffix}"
        n += 1
    return target


def upload_document(payload):
    DOCS.mkdir(exist_ok=True)
    target = safe_filename(payload.get("filename", "upload"))
    target.write_bytes(base64.b64decode(payload["content_base64"]))
    try:
        doc_id = create_record("documents", {
            "title": payload.get("title") or target.stem,
            "type": payload.get("type", ""),
            "path": f"7. Documents/{target.name}",
            "date": date.today().isoformat(),
            "related_ids": payload.get("related_ids", ""),
            "tags": payload.get("tags", ""),
            "notes": payload.get("notes", ""),
            "pillars": payload.get("pillars", ""),
        })
    except ValueError:
        target.unlink(missing_ok=True)
        raise
    return {"id": doc_id, "path": f"7. Documents/{target.name}"}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_json(self, obj, code=200):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def read_body(self):
        length = int(self.headers.get("Content-Length", 0))
        return json.loads(self.rfile.read(length) or b"{}")

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/api/state":
            return self.send_json(load_state())
        rel = path.lstrip("/") or "index.html"
        target = (APP / rel).resolve()
        if not target.is_file() or APP not in target.parents:
            target = APP / "index.html"
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", MIME.get(target.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        try:
            payload = self.read_body()
            if self.path == "/api/records":
                rid = create_record(payload["database"], payload["record"])
                return self.send_json({"ok": True, "id": rid})
            if self.path == "/api/upload":
                return self.send_json({"ok": True, **upload_document(payload)})
            return self.send_json({"ok": False, "error": "unknown endpoint"}, 404)
        except ValueError as e:
            return self.send_json({"ok": False, "error": str(e)}, 400)
        except Exception as e:  # keep the server alive on bad input
            return self.send_json({"ok": False, "error": repr(e)}, 500)

    def do_PUT(self):
        try:
            payload = self.read_body()
            if self.path == "/api/records":
                rid = update_record(payload["database"], payload["id"],
                                    payload["record"])
                return self.send_json({"ok": True, "id": rid})
            return self.send_json({"ok": False, "error": "unknown endpoint"}, 404)
        except ValueError as e:
            return self.send_json({"ok": False, "error": str(e)}, 400)
        except Exception as e:
            return self.send_json({"ok": False, "error": repr(e)}, 500)


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8899
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"CRM running at http://localhost:{port} — Ctrl-C to stop")
    server.serve_forever()


if __name__ == "__main__":
    main()
