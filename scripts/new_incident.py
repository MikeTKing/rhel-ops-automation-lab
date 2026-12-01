#!/usr/bin/env python3
"""Create a numbered incident record from the INC template.

Usage:
    python3 scripts/new_incident.py --summary "Apache 403 on app01" --priority P3 --ci app01
Creates docs/incident-management/records/INC-<year>-<nnn>.md
"""
from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "docs/incident-management/INC-template.md"
RECORDS = ROOT / "docs/incident-management/records"


def next_number(year: int) -> int:
    pattern = re.compile(rf"INC-{year}-(\d+)\.md$")
    numbers = [int(m.group(1)) for p in RECORDS.glob(f"INC-{year}-*.md") if (m := pattern.search(p.name))]
    return max(numbers, default=0) + 1


def set_row(text: str, field: str, value: str) -> str:
    """Fill a `| Field | |` table row from the template."""
    return re.sub(rf"^\| {re.escape(field)} \|.*\|$", lambda _: f"| {field} | {value} |", text, flags=re.M)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--summary", required=True)
    parser.add_argument("--priority", default="P3", choices=["P1", "P2", "P3", "P4"])
    parser.add_argument("--ci", default="", help="Affected host(s) / configuration item(s)")
    parser.add_argument("--reporter", default="")
    args = parser.parse_args()

    now = datetime.now()
    number = f"INC-{now.year}-{next_number(now.year):03d}"
    text = TEMPLATE.read_text(encoding="utf-8").replace("INC-YYYY-NNN", number)
    reported = f"{args.reporter + ' / ' if args.reporter else ''}{now:%Y-%m-%d %H:%M}"
    for field, value in [
        ("Summary", args.summary),
        ("Reported by / time", reported),
        ("Priority", args.priority),
        ("Affected CI(s)", args.ci),
        ("Status", "New"),
    ]:
        text = set_row(text, field, value)

    RECORDS.mkdir(parents=True, exist_ok=True)
    out = RECORDS / f"{number}.md"
    out.write_text(text, encoding="utf-8")
    print(f"Created {out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
