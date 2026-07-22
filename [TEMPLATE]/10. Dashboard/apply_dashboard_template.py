#!/usr/bin/env python3
"""
Stamp a new client dashboard from the reference implementation.

    python3 apply_dashboard_template.py [--config dashboard-variables.toml] [--dry-run]

What it does
------------
1. Copies source.repo_path -> source.dest_path, excluding secrets, caches,
   git history, and raw client data.
2. Rewrites every client-specific literal (ordered, longest-first) from the
   [client]/[airtable]/[vercel] values in the config.
3. Renames app/src/lib/cartel.ts -> <slug>.ts (imports were rewritten in 2).
4. Regenerates app/src/data/periods.json from [periods] and EMPTIES the other
   seed snapshots (so the previous client's financials never travel).
5. Prints the follow-up checklist (SETUP.md phases).

Blank base_id / realm_id are stamped as loud placeholders (REPLACE_WITH_...)
so anything that runs before Phase 2/5 fails visibly instead of silently.
"""
from __future__ import annotations
import argparse, json, re, shutil, sys
from datetime import date
from pathlib import Path

def _mini_toml(text: str) -> dict:
    """Fallback parser for this file's simple TOML subset (py<3.11)."""
    import ast
    data, cur = {}, None
    buf_key, buf = None, ""
    for raw in text.splitlines():
        line = raw.strip()
        if buf_key is not None:                       # continuing a multiline array
            part = line.split("#")[0].strip()         # comments stripped BEFORE bracket check
            buf += " " + part
            if part.endswith("]"):
                cur[buf_key] = ast.literal_eval(buf.rstrip(",").replace(", ]", " ]"))
                buf_key, buf = None, ""
            continue
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            name = line.strip("[]")
            data[name] = {}
            cur = data[name]
            continue
        if "=" in line and cur is not None:
            k, v = line.split("=", 1)
            k = k.strip()
            v = v.split("#")[0].strip() if not v.strip().startswith(("\"", "'")) else v.strip()
            # strip trailing comments outside quotes (simple: rsplit on '#' if not inside quotes)
            if v.startswith(("\"", "'")):
                q = v[0]
                end = v.find(q, 1)
                v_val = v[1:end]
                cur[k] = v_val
            elif v.startswith("["):
                if "]" not in v:
                    buf_key, buf = k, v
                else:
                    cur[k] = ast.literal_eval(v)
            elif v in ("true", "false"):
                cur[k] = v == "true"
            else:
                try:
                    cur[k] = int(v)
                except ValueError:
                    cur[k] = v
    return data

try:
    import tomllib  # py311+
    _load_toml = lambda t: tomllib.loads(t)
except ImportError:
    _load_toml = _mini_toml

# Only the CODE travels. Client documents/exports living alongside the repo
# (payout sheets, statements, raw data) must never reach another client.
INCLUDE_TOP = {"app", "data-pipeline", ".github", ".gitignore", "README.md"}
EXCLUDE_DIRS = {".git", "node_modules", ".next", "__pycache__", ".vercel", "raw", "source"}
EXCLUDE_FILES = {".env.local", "qbo_tokens.json", ".DS_Store"}
TEXT_EXT = {".ts", ".tsx", ".js", ".mjs", ".jsx", ".json", ".py", ".md", ".yml", ".yaml",
            ".css", ".toml", ".txt", ".html", ".gitignore", ".example"}

def is_text(p: Path) -> bool:
    return p.suffix in TEXT_EXT or p.name in {".gitignore", ".gitattributes"}

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default=str(Path(__file__).parent / "dashboard-variables.toml"))
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    cfg = _load_toml(Path(args.config).read_text())
    c, src_cfg = cfg["client"], cfg["source"]
    at, vc, per = cfg["airtable"], cfg["vercel"], cfg["periods"]

    required = {"client.slug": c.get("slug"), "client.display_name": c.get("display_name"),
                "client.short_name": c.get("short_name"), "client.legal_name": c.get("legal_name"),
                "source.dest_path": src_cfg.get("dest_path")}
    missing = [k for k, v in required.items() if not v]
    if missing:
        sys.exit(f"[X] Fill these in {args.config} first: {', '.join(missing)}")

    src, dest = Path(src_cfg["repo_path"]).expanduser(), Path(src_cfg["dest_path"]).expanduser()
    if not src.exists():
        sys.exit(f"[X] source repo not found: {src}")
    if dest.exists() and any(dest.iterdir()):
        sys.exit(f"[X] dest exists and is not empty: {dest}")

    slug = c["slug"]
    storage = cfg.get("branding", {}).get("storage_prefix") or slug
    base_id = at.get("base_id") or "REPLACE_WITH_BASE_ID"
    prod_host = vc.get("prod_url") or f"{vc.get('project') or slug}.vercel.app"
    prod_host = prod_host.replace("https://", "").rstrip("/")
    domain = c.get("client_domain") or "REPLACE_WITH_CLIENT_DOMAIN"
    payout_prefix = re.sub(r"[^A-Za-z0-9]+", "_", c["short_name"]).strip("_")

    # Ordered replacements — LONGEST/most-specific first. Uppercase identifiers
    # (CARTEL_BASE_ID etc.) are intentionally untouched: they're internal names.
    replacements = [
        ("cartel-hair-studio-llc.vercel.app", prod_host),
        ("Cartel Hair Studio LLC", c["legal_name"]),
        (".Cartel Hair Studio", c["display_name"]),
        ("Cartel Hair Studio", c["short_name"]),
        ("cartelstudio.co", domain),
        ("appguBPdhtbMdRv5m", base_id),
        ("Cartel_Payout_", f"{payout_prefix}_Payout_"),
        ("cartel:", f"{storage}:"),
        ("./cartel", f"./{slug}"),          # lib import specifier
        ("lib/cartel", f"lib/{slug}"),      # comments/paths
        ("Cartel", c["short_name"]),        # remaining prose/comments
    ]

    copied, rewritten = 0, 0
    for p in src.rglob("*"):
        rel = p.relative_to(src)
        if rel.parts[0] not in INCLUDE_TOP:
            continue
        if any(part in EXCLUDE_DIRS for part in rel.parts) or p.name in EXCLUDE_FILES:
            continue
        if p.is_dir():
            continue
        out = dest / rel
        if args.dry_run:
            copied += 1
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            if is_text(p):
                try:
                    txt = p.read_text()
                    orig = txt
                    for a, b in replacements:
                        txt = txt.replace(a, b)
                    if txt != orig:
                        rewritten += 1
                    out.write_text(txt)
                except UnicodeDecodeError:
                    shutil.copy2(p, out)
            else:
                shutil.copy2(p, out)
            copied += 1
        except OSError as e:
            print(f"  [warn] skipped {rel}: {e}")

    if args.dry_run:
        print(f"[dry-run] would copy {copied} files from {src} -> {dest}")
        return

    # Rename the base-constants module to the client slug.
    lib = dest / "app" / "src" / "lib"
    if (lib / "cartel.ts").exists():
        (lib / "cartel.ts").rename(lib / f"{slug}.ts")

    # periods.json from [periods]; empty the other seed snapshots.
    data_dir = dest / "app" / "src" / "data"
    ytd = per["ytd_year"]
    periods = [{"id": f"{ytd}_ytd", "label": f"{ytd} YTD", "start": f"{ytd}-01-01",
                "end": f"{ytd}-01-31", "is_ytd": True}]  # sync extends end nightly
    for y in per["history_years"]:
        periods.append({"id": str(y), "label": f"FY {y}", "start": f"{y}-01-01",
                        "end": f"{y}-12-31", "is_ytd": False})
    data_dir.mkdir(parents=True, exist_ok=True)
    (data_dir / "periods.json").write_text(json.dumps(periods, indent=2) + "\n")
    for f in data_dir.glob("*.json"):
        if f.name in ("periods.json",):
            continue
        try:
            old = json.loads(f.read_text())
            f.write_text("{}\n" if isinstance(old, dict) else "[]\n")
        except Exception:
            f.write_text("[]\n")

    # Env example for Vercel/local.
    (dest / "app" / ".env.local.example").write_text(
        "AUTH_SECRET=\nAUTH_SLACK_ID=\nAUTH_SLACK_SECRET=\n"
        f"AUTH_ALLOWED_DOMAINS=purewaterfinancial.com,{domain}\n"
        "AUTH_DEV_BYPASS=1\nDATA_SOURCE=airtable\nAIRTABLE_TOKEN=\n"
        "QBO_CLIENT_ID=\nQBO_CLIENT_SECRET=\n"
    )

    print(f"Stamped {copied} files ({rewritten} rewritten) -> {dest}")
    print(f"  lib module: app/src/lib/{slug}.ts   base_id: {base_id}")
    if base_id.startswith("REPLACE"):
        print("  !! airtable.base_id blank — create the base (SETUP.md Phase 2), then\n"
              f"     search-replace REPLACE_WITH_BASE_ID in {dest} (2 files) or re-stamp.")
    print("\nNext (see SETUP.md): 1 git init+push  2 Airtable base+schema  3 GitHub secrets"
          "\n4 Vercel project+env  5 /admin/qbo OAuth  6 CoA mapping regen  7 first sync + tie-out")
    print(f"\nStamped {date.today().isoformat()} — set meta.status=\"active\" in the toml.")

if __name__ == "__main__":
    main()
