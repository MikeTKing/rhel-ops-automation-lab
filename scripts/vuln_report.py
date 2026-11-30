#!/usr/bin/env python3
"""Summarize OpenSCAP XCCDF results into a CSV and a console summary.

Reads the ``*-results.xml`` files produced by the openscap role (fetched into
reports/oscap/) and outputs:
  * pass/fail/other counts per host
  * a CSV of failed rules with severity, sorted high -> low

Usage:
    python3 scripts/vuln_report.py reports/oscap --csv reports/failed_rules.csv
"""
from __future__ import annotations

import argparse
import csv
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

NS = {"x": "http://checklists.nist.gov/xccdf/1.2"}
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2, "unknown": 3, "info": 4}


def parse_results(path: Path) -> tuple[Counter, list[dict]]:
    """Return (status counts, failed rule details) for one results file."""
    tree = ET.parse(path)
    root = tree.getroot()

    titles = {}
    severities = {}
    for rule in root.iter("{http://checklists.nist.gov/xccdf/1.2}Rule"):
        rid = rule.get("id")
        severities[rid] = rule.get("severity", "unknown")
        title = rule.find("x:title", NS)
        titles[rid] = title.text if title is not None else rid

    counts: Counter = Counter()
    failed: list[dict] = []
    for result in root.iter("{http://checklists.nist.gov/xccdf/1.2}rule-result"):
        status_el = result.find("x:result", NS)
        status = status_el.text if status_el is not None else "unknown"
        counts[status] += 1
        if status == "fail":
            rid = result.get("idref")
            failed.append(
                {
                    "rule_id": rid,
                    "severity": result.get("severity") or severities.get(rid, "unknown"),
                    "title": titles.get(rid, rid),
                }
            )
    return counts, failed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="Directory containing *-results.xml")
    parser.add_argument("--csv", type=Path, help="Write failed rules to this CSV")
    args = parser.parse_args()

    files = sorted(args.directory.glob("*-results.xml"))
    if not files:
        print(f"No *-results.xml files found in {args.directory}", file=sys.stderr)
        return 1

    all_rows: list[dict] = []
    print(f"{'HOST':<14}{'PASS':>6}{'FAIL':>6}{'N/A':>6}{'OTHER':>7}{'SCORE%':>8}")
    for f in files:
        host = f.name.replace("-results.xml", "")
        counts, failed = parse_results(f)
        passed, fail = counts["pass"], counts["fail"]
        na = counts["notapplicable"] + counts["notchecked"]
        other = sum(counts.values()) - passed - fail - na
        scored = passed + fail
        score = (passed / scored * 100) if scored else 0.0
        print(f"{host:<14}{passed:>6}{fail:>6}{na:>6}{other:>7}{score:>8.1f}")
        for row in failed:
            row["host"] = host
            all_rows.append(row)

    all_rows.sort(key=lambda r: (SEVERITY_ORDER.get(r["severity"], 3), r["host"]))

    if args.csv:
        args.csv.parent.mkdir(parents=True, exist_ok=True)
        with args.csv.open("w", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=["host", "severity", "rule_id", "title"])
            writer.writeheader()
            writer.writerows(all_rows)
        print(f"\nWrote {len(all_rows)} failed rules to {args.csv}")

    sev = Counter(r["severity"] for r in all_rows)
    print("\nFailed rules by severity:", dict(sev))
    return 0


if __name__ == "__main__":
    sys.exit(main())
