#!/usr/bin/env python3
"""Build the Automation Execution Report workbook from Playwright's JSON reporter output.

Usage:
  python3 execution_report.py <results.json> <out.xlsx> [--env "Staging"] [--app "App name"]
         [--url https://...] [--build "commit/tag"] [--mapping docs/TEST_MAPPING.md]

Also writes <out>.summary.json next to the workbook (numbers for the Word report).
Requires: openpyxl (pip install openpyxl).
"""
import argparse, json, re, os, datetime as dt
from collections import Counter, defaultdict
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.formatting.rule import CellIsRule

ANSI = re.compile(r"\x1b\[[0-9;]*m")
TCID = re.compile(r"^([A-Z]{2,5}-\d+)\b")

def walk(suite, parents=()):
    title = suite.get("title", "")
    chain = parents + ((title,) if title else ())
    for spec in suite.get("specs", []):
        yield chain, suite.get("file", spec.get("file", "")), spec
    for child in suite.get("suites", []):
        yield from walk(child, chain)

def outcome(test):
    """Map Playwright's test status to a report result."""
    st, exp = test.get("status"), test.get("expectedStatus")
    last = (test.get("results") or [{}])[-1].get("status")
    if st == "skipped":
        return "Skipped"
    if st == "flaky":
        return "Flaky"
    if st == "expected":
        return "Expected fail (known issue)" if exp == "failed" else "Passed"
    if st == "unexpected":
        return "Unexpected pass (check defect)" if exp == "failed" and last == "passed" else "Failed"
    return st or "Unknown"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results"); ap.add_argument("out")
    ap.add_argument("--env", default=""); ap.add_argument("--app", default="")
    ap.add_argument("--url", default=""); ap.add_argument("--build", default="")
    a = ap.parse_args()

    data = json.load(open(a.results))
    stats = data.get("stats", {})
    rows = []
    for top in data.get("suites", []):
        for chain, file, spec in walk(top):
            parts = file.replace("\\", "/").split("/")
            module = parts[-2] if len(parts) > 1 else "(root)"
            tags = ["@" + t for t in spec.get("tags", [])]
            title = spec["title"]
            m = TCID.match(title)
            for t in spec.get("tests", []):
                res = t.get("results", [])
                last = res[-1] if res else {}
                err = ANSI.sub("", (last.get("error") or {}).get("message", "") or "")
                attach = [x.get("path", "") for r in res for x in r.get("attachments", []) if x.get("path")]
                notes = "; ".join(f"{n.get('type')}: {n.get('description','')}" for n in t.get("annotations", []))
                rows.append(dict(
                    tc=m.group(1) if m else "", module=module, file=file, suite=" › ".join(chain[1:]),
                    title=title, tags=" ".join(tags), project=t.get("projectName") or "default",
                    result=outcome(t), attempts=len(res), duration=round(sum(r.get("duration", 0) for r in res) / 1000, 1),
                    error=err.split("\nCall log:")[0].strip()[:1500], notes=notes,
                    screenshot=next((p for p in attach if p.endswith(".png")), ""),
                    trace=next((p for p in attach if p.endswith(".zip")), ""),
                    video=next((p for p in attach if p.endswith(".webm")), ""),
                ))

    counts = Counter(r["result"] for r in rows)
    executed = sum(v for k, v in counts.items() if k != "Skipped")
    passed_like = counts["Passed"] + counts["Expected fail (known issue)"]
    pass_rate = passed_like / executed if executed else 0
    by_mod = defaultdict(Counter)
    for r in rows: by_mod[r["module"]][r["result"]] += 1
    start = stats.get("startTime", "")
    dur_min = round(stats.get("duration", 0) / 60000, 1)

    # ---------- workbook ----------
    F = "Arial"; navy = PatternFill("solid", fgColor="1F3864")
    hfont = Font(name=F, bold=True, color="FFFFFF", size=10); body = Font(name=F, size=10); bold = Font(name=F, bold=True, size=10)
    th = Side(style="thin", color="BFBFBF"); bd = Border(left=th, right=th, top=th, bottom=th)
    wrap = Alignment(wrap_text=True, vertical="top")
    COLORS = {"Passed": ("C6EFCE", "006100"), "Failed": ("FFC7CE", "9C0006"), "Flaky": ("FFEB9C", "9C5700"),
              "Skipped": ("EDEDED", "404040"), "Expected fail (known issue)": ("DDEBF7", "1F4E78"),
              "Unexpected pass (check defect)": ("E2EFDA", "375623")}

    def header(ws, r, heads, widths):
        for j, (h, w) in enumerate(zip(heads, widths), 1):
            c = ws.cell(r, j, h); c.font = hfont; c.fill = navy; c.border = bd; c.alignment = Alignment(wrap_text=True, vertical="center")
            ws.column_dimensions[c.column_letter].width = w

    def colorize(ws, rng):
        for v, (fill, font) in COLORS.items():
            ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{v}"'],
                fill=PatternFill("solid", fgColor=fill), font=Font(name=F, bold=True, color=font)))

    wb = Workbook()
    # Results
    res = wb.active; res.title = "Results"
    H = ["TC ID", "Module", "Test title", "Tags", "Browser", "Result", "Attempts", "Duration (s)", "Failure classification", "Error (first lines)", "Annotations", "Screenshot", "Trace", "Spec file"]
    header(res, 1, H, [10, 16, 50, 22, 11, 22, 9, 11, 22, 60, 30, 30, 30, 34])
    for i, r in enumerate(rows, 2):
        vals = [r["tc"], r["module"], r["title"], r["tags"], r["project"], r["result"], r["attempts"], r["duration"],
                "" if r["result"] in ("Passed", "Skipped", "Expected fail (known issue)") else "To classify",
                r["error"], r["notes"], r["screenshot"], r["trace"], r["file"]]
        for j, v in enumerate(vals, 1):
            c = res.cell(i, j, v); c.font = body; c.alignment = wrap; c.border = bd
    n = len(rows) + 1
    res.freeze_panes = "C2"; res.auto_filter.ref = f"A1:N{n}"; colorize(res, f"F2:F{n}")

    # Failures (to analyse)
    fl = wb.create_sheet("Failures")
    header(fl, 1, ["TC ID", "Test title", "Result", "Classification (Script / Application / Environment)", "Defect ID", "Root cause", "Action", "Owner", "Error"], [10, 46, 20, 24, 12, 40, 34, 14, 60])
    k = 2
    for r in rows:
        if r["result"] in ("Failed", "Flaky", "Unexpected pass (check defect)"):
            for j, v in enumerate([r["tc"], r["title"], r["result"], "", "", "", "", "", r["error"]], 1):
                c = fl.cell(k, j, v); c.font = body; c.alignment = wrap; c.border = bd
            k += 1
    fl.freeze_panes = "B2"; colorize(fl, f"C2:C{max(k-1,2)}")

    # Summary (first)
    s = wb.create_sheet("Summary", 0)
    s["A1"] = f"{a.app or 'Application'} – Automation Execution Report"; s["A1"].font = Font(name=F, bold=True, size=14)
    meta = [("Application URL", a.url), ("Environment", a.env), ("Build / version", a.build),
            ("Run started (UTC)", start.replace("T", " ")[:19]), ("Duration", f"{dur_min} min"),
            ("Browsers", ", ".join(sorted({r['project'] for r in rows}))), ("Report generated", dt.datetime.now().strftime("%Y-%m-%d %H:%M"))]
    for i, (k1, v) in enumerate(meta, 3):
        s.cell(i, 1, k1).font = bold; s.cell(i, 2, v).font = body
    r0 = 4 + len(meta)
    s.cell(r0, 1, "Overall result").font = Font(name=F, bold=True, size=12)
    header(s, r0 + 1, ["Result", "Tests", "% of total"], [34, 12, 12])
    order = ["Passed", "Failed", "Flaky", "Expected fail (known issue)", "Unexpected pass (check defect)", "Skipped"]
    for i, k1 in enumerate(order, r0 + 2):
        s.cell(i, 1, k1).font = body
        s.cell(i, 2, f'=COUNTIF(Results!$F:$F,A{i})').font = body
        c = s.cell(i, 3, f"=IFERROR(B{i}/B{r0+2+len(order)},0)"); c.number_format = "0.0%"; c.font = body
        for j in (1, 2, 3): s.cell(i, j).border = bd
    tr = r0 + 2 + len(order)
    s.cell(tr, 1, "Total").font = bold; s.cell(tr, 2, f"=SUM(B{r0+2}:B{tr-1})").font = bold
    s.cell(tr + 1, 1, "Pass rate (executed, known issues counted as expected)").font = bold
    c = s.cell(tr + 1, 2, f"=IFERROR((B{r0+2}+B{r0+5})/(B{tr}-B{tr-1}),0)"); c.number_format = "0.0%"; c.font = bold
    colorize(s, f"A{r0+2}:A{tr-1}")

    m0 = tr + 3
    s.cell(m0, 1, "By module").font = Font(name=F, bold=True, size=12)
    header(s, m0 + 1, ["Module", "Tests", "Passed", "Failed", "Flaky", "Known issue", "Skipped"], [34, 12, 12, 12, 12, 14, 12])
    for i, mod in enumerate(sorted(by_mod), m0 + 2):
        s.cell(i, 1, mod)
        s.cell(i, 2, f'=COUNTIF(Results!$B:$B,A{i})')
        for j, k1 in enumerate(["Passed", "Failed", "Flaky", "Expected fail (known issue)", "Skipped"], 3):
            s.cell(i, j, f'=COUNTIFS(Results!$B:$B,$A{i},Results!$F:$F,"{k1}")')
        for j in range(1, 8): s.cell(i, j).border = bd; s.cell(i, j).font = body
    s.column_dimensions["A"].width = 44; s.column_dimensions["B"].width = 40

    for ws in wb.worksheets:
        ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
        ws.sheet_properties.pageSetUpPr.fitToPage = True
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    wb.save(a.out)

    summary = dict(app=a.app, url=a.url, env=a.env, build=a.build, start=start, duration_min=dur_min,
                   total=len(rows), counts=dict(counts), executed=executed, pass_rate=round(pass_rate * 100, 1),
                   by_module={m: dict(c) for m, c in by_mod.items()},
                   failures=[{k2: r[k2] for k2 in ("tc", "title", "result", "error", "screenshot")} for r in rows
                             if r["result"] in ("Failed", "Flaky", "Unexpected pass (check defect)")],
                   known_issues=[{k2: r[k2] for k2 in ("tc", "title", "notes")} for r in rows if r["result"] == "Expected fail (known issue)"])
    json.dump(summary, open(os.path.splitext(a.out)[0] + ".summary.json", "w"), indent=1)
    print(json.dumps({k2: summary[k2] for k2 in ("total", "counts", "pass_rate", "duration_min")}))

if __name__ == "__main__":
    main()
