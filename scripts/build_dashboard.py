#!/usr/bin/env python3
"""Build a self-contained HTML compliance and patch dashboard.

Inputs
  * OpenSCAP XCCDF results   reports/oscap/<host>-results.xml   (make scan)
  * Patch reports (optional) reports/patch/<host>/advisories-*.txt and changes-*.diff
                             (fetched by the patching role during make patch)
  * A baseline results dir   (optional) to show the score change since an earlier scan

Output
  One HTML file with no external dependencies (works offline, easy to attach to a CHG
  record). Light and dark themes follow the OS setting.

Usage
    python3 scripts/build_dashboard.py reports/oscap \
        --patch-dir reports/patch --out reports/dashboard.html
    # before/after comparison:
    python3 scripts/build_dashboard.py reports/oscap --baseline reports/oscap-before
"""
from __future__ import annotations

import argparse
import html
import importlib.util
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

XCCDF = "{http://checklists.nist.gov/xccdf/1.2}"
SEV_ORDER = ["high", "medium", "low", "unknown"]
SEV_MARK = {"high": "▲", "medium": "◆", "low": "●", "unknown": "○"}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def load_vuln_report():
    """Reuse the XCCDF parser from vuln_report.py (same folder)."""
    path = Path(__file__).with_name("vuln_report.py")
    spec = importlib.util.spec_from_file_location("vuln_report", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def nice_title(rule_id: str, title: str) -> str:
    """Raw result files may lack rule titles; fall back to a readable rule id."""
    if title and title != rule_id:
        return title
    short = re.sub(r"^xccdf_org\.ssgproject\.content_rule_", "", rule_id)
    return short.replace("_", " ")


def read_scans(directory: Path, vr) -> dict[str, dict]:
    scans: dict[str, dict] = {}
    for path in sorted(directory.glob("*-results.xml")):
        host = path.name[: -len("-results.xml")]
        counts, failed = vr.parse_results(path)
        root = ET.parse(path).getroot()
        profile, scanned = "", ""
        for el in root.iter():
            if el.tag == XCCDF + "TestResult":
                scanned = el.get("end-time", "")[:16].replace("T", " ")
            elif el.tag == XCCDF + "profile" and el.get("idref"):
                profile = el.get("idref")
        passed, fail = counts["pass"], counts["fail"]
        scored = passed + fail
        scans[host] = {
            "pass": passed,
            "fail": fail,
            "other": sum(counts.values()) - passed - fail,
            "score": (passed / scored * 100) if scored else 0.0,
            "failed": failed,
            "profile": profile.replace("xccdf_org.ssgproject.content_profile_", ""),
            "scanned": scanned,
        }
    return scans


def read_patch(patch_dir: Path | None, host: str) -> dict:
    """Latest advisory list and package-change diff for a host (None if absent)."""
    info = {"advisories": None, "changed": None}
    if not patch_dir:
        return info
    host_dir = patch_dir / host
    advisories = sorted(host_dir.glob("advisories-*.txt"))
    changes = sorted(host_dir.glob("changes-*.diff"))
    if advisories:
        lines = advisories[-1].read_text(errors="replace").splitlines()
        info["advisories"] = sum(1 for ln in lines if "/Sec." in ln)
    if changes:
        lines = changes[-1].read_text(errors="replace").splitlines()
        info["changed"] = sum(1 for ln in lines if ln.startswith(">"))
    return info


def delta_html(delta: float | None) -> str:
    if delta is None:
        return ""
    if abs(delta) < 0.05:
        return '<span class="delta flat">■ no change vs baseline</span>'
    cls, arrow = ("up", "▲") if delta > 0 else ("down", "▼")
    return f'<span class="delta {cls}">{arrow} {delta:+.1f} pts vs baseline</span>'


def tile(label: str, value: str, note: str = "") -> str:
    return (
        f'<div class="tile"><div class="tile-label">{esc(label)}</div>'
        f'<div class="tile-value">{esc(value)}</div>'
        f'<div class="tile-note">{note}</div></div>'
    )


CSS = """
.viz-root {
  color-scheme: light;
  --surface: #ffffff; --page: #f9f9f9;
  --ink: #191919; --ink-2: #666666;
  --grid: #e7e7e7; --baseline: #c2c2c2; --border: rgba(11,11,11,0.10);
  --series: #257de0; --good-text: #006c10; --bad-text: #dc3c3d;
}
@media (prefers-color-scheme: dark) {
  :root:where(:not([data-theme="light"])) .viz-root {
    color-scheme: dark;
    --surface: #191919; --page: #0b0b0b;
    --ink: #efefef; --ink-2: #9c9c9c;
    --grid: #303030; --baseline: #474747; --border: rgba(255,255,255,0.10);
    --series: #338ced; --good-text: #53c556; --bad-text: #eb6263;
  }
}
:root[data-theme="dark"] .viz-root {
  color-scheme: dark;
  --surface: #191919; --page: #0b0b0b;
  --ink: #efefef; --ink-2: #9c9c9c;
  --grid: #303030; --baseline: #474747; --border: rgba(255,255,255,0.10);
  --series: #338ced; --good-text: #53c556; --bad-text: #eb6263;
}
* { box-sizing: border-box; }
body { margin: 0; }
.viz-root {
  background: var(--page); color: var(--ink);
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
  padding: 32px 20px 48px; min-height: 100vh;
}
.wrap { max-width: 1040px; margin: 0 auto; }
h1 { font-size: 22px; font-weight: 600; margin: 0 0 4px; }
.sub { color: var(--ink-2); font-size: 13px; margin: 0 0 24px; }
.card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 12px; padding: 20px; margin-bottom: 16px;
}
.card h2 { font-size: 14px; font-weight: 600; margin: 0 0 4px; }
.card .cap { color: var(--ink-2); font-size: 12px; margin: 0 0 16px; }
.hero { font-size: 56px; font-weight: 600; line-height: 1.05; letter-spacing: -0.02em; }
.hero-label { color: var(--ink-2); font-size: 13px; margin-bottom: 6px; }
.top { display: grid; grid-template-columns: 1.1fr 2fr; gap: 16px; margin-bottom: 16px; }
.top .card { margin: 0; }
.tiles { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; }
.tile { border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; }
.tile-label { color: var(--ink-2); font-size: 12px; }
.tile-value { font-size: 26px; font-weight: 600; margin-top: 2px; }
.tile-note { color: var(--ink-2); font-size: 12px; min-height: 16px; }
.delta { font-size: 12px; font-weight: 600; }
.delta.up { color: var(--good-text); } .delta.down { color: var(--bad-text); }
.delta.flat { color: var(--ink-2); }
.rows { display: grid; gap: 10px; }
.row { display: grid; grid-template-columns: 110px 1fr 64px; gap: 12px; align-items: center; font-size: 13px; }
.row .val { text-align: right; font-variant-numeric: tabular-nums; }
.track {
  height: 14px; border-left: 1px solid var(--baseline);
  background-image: linear-gradient(to right, var(--grid) 1px, transparent 1px);
  background-size: 25% 100%;
}
.bar { height: 14px; background: var(--series); border-radius: 0 4px 4px 0; min-width: 2px; }
.axis { display: grid; grid-template-columns: 110px 1fr 64px; gap: 12px;
  color: var(--ink-2); font-size: 11px; margin-top: 6px; }
.axis span:nth-child(2) { display: flex; justify-content: space-between; }
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th { text-align: left; color: var(--ink-2); font-weight: 500; font-size: 12px;
  border-bottom: 1px solid var(--baseline); padding: 6px 8px; }
td { border-bottom: 1px solid var(--grid); padding: 7px 8px; vertical-align: top; }
th.n, td.n { text-align: right; font-variant-numeric: tabular-nums; }
.sev { white-space: nowrap; }
.filters { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
.filters select, .filters input {
  font: inherit; font-size: 13px; color: var(--ink); background: var(--surface);
  border: 1px solid var(--baseline); border-radius: 8px; padding: 6px 10px;
}
.filters input { flex: 1; min-width: 180px; }
.count { color: var(--ink-2); font-size: 12px; margin: 0 0 8px; }
.foot { color: var(--ink-2); font-size: 12px; margin-top: 8px; }
#tip {
  position: fixed; z-index: 10; pointer-events: none; background: var(--ink); color: var(--surface);
  font-size: 12px; padding: 6px 9px; border-radius: 6px; max-width: 280px;
}
[hidden] { display: none !important; }
@media (max-width: 720px) { .top { grid-template-columns: 1fr; } .row { grid-template-columns: 80px 1fr 56px; } }
"""

JS = """
(function () {
  var tip = document.getElementById('tip');
  function show(el, x, y) {
    tip.textContent = el.getAttribute('data-tip'); tip.hidden = false;
    tip.style.left = Math.max(8, Math.min(x + 14, window.innerWidth - tip.offsetWidth - 8)) + 'px';
    tip.style.top = (y + 14) + 'px';
  }
  document.addEventListener('mousemove', function (e) {
    var t = e.target.closest('[data-tip]');
    if (t) { show(t, e.clientX, e.clientY); } else { tip.hidden = true; }
  });
  document.addEventListener('focusin', function (e) {
    var t = e.target.closest('[data-tip]');
    if (t) { var r = t.getBoundingClientRect(); show(t, r.left, r.bottom); }
  });
  document.addEventListener('focusout', function () { tip.hidden = true; });

  var host = document.getElementById('f-host'), sev = document.getElementById('f-sev'),
      q = document.getElementById('f-q'), n = document.getElementById('f-count'),
      rows = Array.prototype.slice.call(document.querySelectorAll('#rules tbody tr'));
  function apply() {
    var shown = 0, term = q.value.toLowerCase();
    rows.forEach(function (r) {
      var ok = (!host.value || r.dataset.host === host.value) &&
               (!sev.value || r.dataset.sev === sev.value) &&
               (!term || r.dataset.text.indexOf(term) !== -1);
      r.hidden = !ok; if (ok) { shown++; }
    });
    n.textContent = shown + ' of ' + rows.length + ' failed rules shown';
  }
  [host, sev].forEach(function (el) { el.addEventListener('change', apply); });
  q.addEventListener('input', apply); apply();
})();
"""


def build_html(scans, patch, baseline, title, source_note) -> str:
    hosts = sorted(scans, key=lambda h: (-scans[h]["score"], h))
    avg = sum(s["score"] for s in scans.values()) / len(scans)
    all_failed = [dict(r, host=h) for h in scans for r in scans[h]["failed"]]
    sev_counts = {s: 0 for s in SEV_ORDER}
    for row in all_failed:
        sev_counts[row["severity"] if row["severity"] in sev_counts else "unknown"] += 1

    base_avg = None
    if baseline:
        shared = [h for h in scans if h in baseline]
        if shared:
            base_avg = sum(baseline[h]["score"] for h in shared) / len(shared)
    hero_delta = delta_html(avg - base_avg) if base_avg is not None else ""

    adv_vals = [patch[h]["advisories"] for h in hosts if patch[h]["advisories"] is not None]
    chg_vals = [patch[h]["changed"] for h in hosts if patch[h]["changed"] is not None]
    adv_total = str(sum(adv_vals)) if adv_vals else "n/a"
    chg_total = str(sum(chg_vals)) if chg_vals else "n/a"

    profiles = sorted({s["profile"] for s in scans.values() if s["profile"]})
    scanned = max((s["scanned"] for s in scans.values()), default="")
    sub = " · ".join(
        x for x in [
            f"Profile: {', '.join(profiles)}" if profiles else "",
            f"Last scan: {scanned}" if scanned else "",
            f"Built {datetime.now().strftime('%Y-%m-%d %H:%M')}",
        ] if x
    )

    tiles = "".join([
        tile("Hosts scanned", str(len(scans))),
        tile("Failed rules", str(len(all_failed))),
        tile("High-severity failures", str(sev_counts["high"])),
        tile("Security advisories (pre-patch)", adv_total,
             f"{chg_total} packages updated" if chg_vals else "run make patch to collect"),
    ])

    # Compliance score bars: ranked, one hue, value printed beside each bar
    score_rows = []
    for h in hosts:
        s = scans[h]
        tip = f"{h}: {s['score']:.1f}% — {s['pass']} pass, {s['fail']} fail"
        score_rows.append(
            f'<div class="row"><div>{esc(h)}</div>'
            f'<div class="track" tabindex="0" role="img" aria-label="{esc(tip)}" data-tip="{esc(tip)}">'
            f'<div class="bar" style="width:{s["score"]:.1f}%"></div></div>'
            f'<div class="val">{s["score"]:.1f}%</div></div>'
        )
    axis = '<div class="axis"><span></span><span><span>0%</span><span>50%</span><span>100%</span></span><span></span></div>'

    # Failed-rule counts by severity, one hue, natural severity order
    top_sev = max(sev_counts.values()) or 1
    sev_rows = []
    for sev in SEV_ORDER:
        if sev == "unknown" and not sev_counts[sev]:
            continue
        c = sev_counts[sev]
        tip = f"{sev.capitalize()}: {c} failed rules across all hosts"
        sev_rows.append(
            f'<div class="row"><div class="sev">{SEV_MARK[sev]} {sev.capitalize()}</div>'
            f'<div class="track" tabindex="0" role="img" aria-label="{esc(tip)}" data-tip="{esc(tip)}">'
            f'<div class="bar" style="width:{c / top_sev * 100:.1f}%"></div></div>'
            f'<div class="val">{c}</div></div>'
        )

    # Host table (the table view of the charts above)
    host_rows = []
    for h in hosts:
        s, p = scans[h], patch[h]
        d = delta_html(s["score"] - baseline[h]["score"]) if baseline and h in baseline else ""
        highs = sum(1 for r in s["failed"] if r["severity"] == "high")
        host_rows.append(
            f'<tr><td>{esc(h)}</td><td class="n">{s["score"]:.1f}% {d}</td>'
            f'<td class="n">{s["pass"]}</td><td class="n">{s["fail"]}</td><td class="n">{highs}</td>'
            f'<td class="n">{"n/a" if p["advisories"] is None else p["advisories"]}</td>'
            f'<td class="n">{"n/a" if p["changed"] is None else p["changed"]}</td></tr>'
        )

    # Failed rules, worst severity first
    order = {s: i for i, s in enumerate(SEV_ORDER)}
    all_failed.sort(key=lambda r: (order.get(r["severity"], 3), r["host"], r["rule_id"]))
    rule_rows = []
    for r in all_failed:
        sev = r["severity"] if r["severity"] in order else "unknown"
        text = nice_title(r["rule_id"], r["title"])
        rule_rows.append(
            f'<tr data-host="{esc(r["host"])}" data-sev="{sev}" '
            f'data-text="{esc((text + " " + r["rule_id"]).lower())}">'
            f'<td>{esc(r["host"])}</td><td class="sev">{SEV_MARK[sev]} {sev.capitalize()}</td>'
            f'<td>{esc(text)}</td></tr>'
        )
    host_opts = "".join(f'<option value="{esc(h)}">{esc(h)}</option>' for h in sorted(scans))

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title><style>{CSS}</style></head>
<body><div class="viz-root"><div class="wrap">
<h1>{esc(title)}</h1><p class="sub">{esc(sub)}</p>

<div class="top">
  <div class="card"><div class="hero-label">Average compliance score</div>
    <div class="hero">{avg:.1f}%</div><div>{hero_delta}</div></div>
  <div class="card"><div class="tiles">{tiles}</div></div>
</div>

<div class="card"><h2>Compliance score by host</h2>
  <p class="cap">Passed rules as a share of passed plus failed. Higher is better.</p>
  <div class="rows">{''.join(score_rows)}</div>{axis}</div>

<div class="card"><h2>Failed rules by severity</h2>
  <p class="cap">All hosts combined.</p>
  <div class="rows">{''.join(sev_rows)}</div></div>

<div class="card"><h2>Host summary</h2>
  <p class="cap">The values behind the charts, plus patch data when available.</p>
  <table><thead><tr><th>Host</th><th class="n">Score</th><th class="n">Pass</th><th class="n">Fail</th>
  <th class="n">High fails</th><th class="n">Advisories</th><th class="n">Pkgs updated</th></tr></thead>
  <tbody>{''.join(host_rows)}</tbody></table></div>

<div class="card"><h2>Failed rules</h2>
  <div class="filters">
    <select id="f-host" aria-label="Filter by host"><option value="">All hosts</option>{host_opts}</select>
    <select id="f-sev" aria-label="Filter by severity"><option value="">All severities</option>
      <option value="high">High</option><option value="medium">Medium</option>
      <option value="low">Low</option><option value="unknown">Unknown</option></select>
    <input id="f-q" type="search" placeholder="Search rules" aria-label="Search rules"></div>
  <p class="count" id="f-count"></p>
  <table id="rules"><thead><tr><th>Host</th><th>Severity</th><th>Rule</th></tr></thead>
  <tbody>{''.join(rule_rows)}</tbody></table></div>

<p class="foot">{esc(source_note)}</p>
</div></div><div id="tip" hidden></div><script>{JS}</script></body></html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("results_dir", type=Path, help="Directory with <host>-results.xml files")
    parser.add_argument("--patch-dir", type=Path, help="Directory with <host>/advisories-*.txt, changes-*.diff")
    parser.add_argument("--baseline", type=Path, help="Earlier results dir to compare scores against")
    parser.add_argument("--out", type=Path, default=Path("reports/dashboard.html"))
    parser.add_argument("--title", default="Compliance and patch status")
    args = parser.parse_args()

    vr = load_vuln_report()
    scans = read_scans(args.results_dir, vr)
    if not scans:
        print(f"No *-results.xml files found in {args.results_dir}", file=sys.stderr)
        return 1
    baseline = read_scans(args.baseline, vr) if args.baseline else None
    patch = {h: read_patch(args.patch_dir, h) for h in scans}

    note = f"Sources: {args.results_dir}" + (f", {args.patch_dir}" if args.patch_dir else "")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(build_html(scans, patch, baseline, args.title, note), encoding="utf-8")
    print(f"Wrote {args.out} ({len(scans)} hosts)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
