#!/usr/bin/env python3
"""Lint the Purewater Ventures LLM wiki.

Checks the integrity rules defined in the llmwiki CLAUDE.md schema:
  1. Every wiki page is listed in wiki/index.md, and every page the
     index links to exists.
  2. Every relative markdown link in wiki pages resolves.
  3. Related-section links between wiki pages are bidirectional.
  4. Every page's frontmatter is complete (title, topic, created,
     updated, sources) and every listed source resolves to a file
     under raw/.
  5. Every page has the required sections.

Exits 0 when clean, 1 when any error is found. No dependencies
outside the standard library.
"""

import re
import sys
from pathlib import Path

LLMWIKI = Path(__file__).resolve().parent
WIKI = LLMWIKI / "wiki"
RAW = LLMWIKI / "raw"

REQUIRED_FRONTMATTER = ["title", "topic", "created", "updated", "sources"]
REQUIRED_SECTIONS = [
    "## Summary",
    "## Details",
    "## Contradictions & open questions",
    "## Related",
]
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)#\s]+)\)")

errors = []


def err(msg):
    errors.append(msg)


def parse_frontmatter(text, page):
    if not text.startswith("---\n"):
        err(f"{page}: missing frontmatter")
        return {}
    end = text.find("\n---", 4)
    if end == -1:
        err(f"{page}: unterminated frontmatter")
        return {}
    fm, key = {}, None
    for line in text[4:end].splitlines():
        m = re.match(r"^(\w+):\s*(.*)$", line)
        if m:
            key = m.group(1)
            fm[key] = m.group(2).strip() or []
        elif re.match(r"^\s+-\s+", line) and key and isinstance(fm[key], list):
            fm[key].append(line.split("-", 1)[1].strip())
    return fm


def rel(path):
    return path.relative_to(LLMWIKI)


def main():
    if not WIKI.is_dir() or not RAW.is_dir():
        err("wiki/ or raw/ directory missing")
        print_report()

    index = WIKI / "index.md"
    log = WIKI / "log.md"
    for f in (index, log):
        if not f.is_file():
            err(f"missing {rel(f)}")

    pages = sorted(
        p for p in WIKI.rglob("*.md") if p not in (index, log)
    )

    # 1. Index integrity: index links resolve, every page is indexed.
    indexed = set()
    if index.is_file():
        for target in LINK_RE.findall(index.read_text()):
            resolved = (WIKI / target).resolve()
            if resolved.is_file():
                indexed.add(resolved)
            else:
                err(f"wiki/index.md: broken link '{target}'")
    for page in pages:
        if page.resolve() not in indexed:
            err(f"{rel(page)}: not listed in wiki/index.md")

    # Per-page checks.
    related = {}  # page -> set of wiki pages it links to
    for page in pages:
        text = page.read_text()
        name = rel(page)

        # 4. Frontmatter completeness and source resolution.
        fm = parse_frontmatter(text, name)
        for key in REQUIRED_FRONTMATTER:
            if key not in fm or fm[key] in ("", []):
                err(f"{name}: frontmatter missing '{key}'")
        for src in fm.get("sources", []) or []:
            resolved = (page.parent / src).resolve()
            if not resolved.is_file():
                err(f"{name}: source does not resolve: '{src}'")
            elif RAW not in resolved.parents:
                err(f"{name}: source is not under raw/: '{src}'")

        # 5. Required sections.
        for section in REQUIRED_SECTIONS:
            if not re.search(rf"^{re.escape(section)}\s*$", text, re.M):
                err(f"{name}: missing section '{section}'")

        # 2. All relative links resolve.
        body = text[text.find("\n---", 4) + 4:] if text.startswith("---\n") else text
        links = set()
        for target in LINK_RE.findall(body):
            if "://" in target:
                continue
            resolved = (page.parent / target).resolve()
            if not resolved.is_file():
                err(f"{name}: broken link '{target}'")
            elif WIKI in resolved.parents and resolved.suffix == ".md":
                links.add(resolved)
        related[page.resolve()] = links

    # 3. Wiki-to-wiki links are bidirectional.
    for page, links in related.items():
        for target in links:
            if target in related and page not in related[target]:
                err(
                    f"{rel(Path(target))}: missing backlink to "
                    f"{rel(Path(page))} (links must be bidirectional)"
                )

    print_report(len(pages))


def print_report(page_count=0):
    if errors:
        print(f"llmwiki lint: {len(errors)} error(s)")
        for e in errors:
            print(f"  ERROR {e}")
        sys.exit(1)
    print(f"llmwiki lint: OK ({page_count} pages)")
    sys.exit(0)


if __name__ == "__main__":
    main()
