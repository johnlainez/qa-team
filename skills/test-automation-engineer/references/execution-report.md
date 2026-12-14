# Automation Execution Report

Produce this when the user shares the results of a run on their machine: smoke, regression or the
full suite.
The report is for managers and stakeholders, so write it so someone who has never opened the code
can tell whether the build is healthy.

## Inputs

- `test-results/results.json`, from the JSON reporter, which must be enabled in
  `playwright.config.ts`: `['json', { outputFile: 'test-results/results.json' }]`.
- `playwright-report/`, the HTML report, with screenshots, videos and traces of failures.
- The functional workbook and the Key Issues / Defects lists, used to link failures to known
  defects.

## Step 1 – Build the workbook

```bash
pip install openpyxl   # once
python3 <this skill>/scripts/execution_report.py test-results/results.json \
  reports/<App>_Automation_Execution_Report_<YYYY-MM-DD>.xlsx \
  --app "<App>" --env "<Staging>" --url "<BASE_URL>" --build "<git short SHA or release>"
```

This creates the workbook and a `.summary.json` file holding the numbers for the Word report.

**Summary sheet**:
- run metadata;
- counts by result, with live formulas;
- pass rate;
- a by-module table.

**Results sheet**: one row per test per browser, with these columns:
- TC ID, module, title, tags, browser;
- result, attempts, duration;
- failure classification, error;
- screenshot and trace paths.

The result values are:

| Result | Meaning |
|---|---|
| Passed | Passed on the first attempt |
| Failed | Failed on every attempt |
| Flaky | Failed, then passed on retry. Treat this as unreliable, not as a pass. |
| Expected fail (known issue) | A `@known-issue` test that failed as expected because of a logged defect |
| Unexpected pass (check defect) | A known-issue test that passed. The defect may be fixed; retest manually and remove `test.fail()`. |
| Skipped | Not run |

**Failures sheet**: one row per Failed, Flaky or Unexpected pass test. Fill it in by reading the
error, screenshot and trace (`npx playwright show-trace <trace.zip>`):
- **Classification**:
  - **Script** – wrong locator, missing wait, or a data collision;
  - **Application** – a real bug; link the defect ID or log a new one;
  - **Environment** – the site is down, slow, or credentials have expired.
- Defect ID, root cause in one line, action, and owner.

Set the "Failure classification" column on the Results sheet to match.

After filling it in, recalculate with the xlsx skill's `recalc.py`. If that is not available, open
the workbook once in Excel or LibreOffice.

## Step 2 – Write the Word report (`<App>_Automation_Execution_Report_<date>.docx`)

Build it with docx-js (see the docx skill). A4 unless the user says otherwise. Two to four pages:

1. **Title block**:
   - app, "Automation Execution Report", run date;
   - environment, build, browsers;
   - suite (smoke / regression / full), duration.
2. **Executive summary**, three to five sentences: overall verdict (see below), pass rate, the number
   of new failures, and the most important finding.
3. **Results at a glance**:
   - a table of result → count → %;
   - a by-module table;
   - optionally a simple bar chart image of results by module (see the dataviz skill).
4. **Failures and analysis**: a table with TC ID | Test | Result | Classification | Defect | Action.
   Add a screenshot for each Application failure (max 6; the rest stay in the HTML report).
5. **Known issues still open**: the known-issue tests that failed as expected, with their defect IDs.
6. **Defects possibly fixed**: any Unexpected pass tests.
7. **Flaky tests**: each with a likely cause and the planned fix.
8. **Coverage**: automated tests vs automation candidates; candidates not yet automated.
9. **Recommendations / next steps**, for example: retest DEF-03, stabilise 2 flaky tests,
   ask developers for `data-testid` on the Tags field.
10. **Appendix**:
    - how to open the HTML report (`npx playwright show-report`);
    - the location of traces;
    - the command used for the run.

### Overall verdict

- **Green – Ready**: no Failed tests and no Flaky tests. Known issues are only those already accepted.
- **Amber – Ready with risks**: only Environment failures or Flaky tests, or Application failures of
  Low/Medium severity that are already logged.
- **Red – Not ready**: any new Application failure of High severity, or a smoke-suite failure.

## Step 3 – Deliver

- Save both files to `reports/` in the automation project and to `05-deliverables/`.
- Zip `playwright-report/` alongside them, so stakeholders can open the interactive report.
- Send the files, plus a three-line chat summary: verdict, pass rate, and the top failure.
- Append the run to `PROJECT_LOG.md`: date, suite, counts and verdict. Over time this becomes the
  trend history. When a previous report exists, add a "Change since last run" line to the executive
  summary: new failures, fixed tests, and the change in pass rate.
