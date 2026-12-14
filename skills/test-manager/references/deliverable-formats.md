# Deliverable formats (shared by Test Manager and Software Tester)

All workbooks use openpyxl with:

- **Font**: Arial 10.
- **Header row**: navy fill `1F3864`, white bold text.
- **Cells**: thin grey borders (`BFBFBF`), wrap text, top alignment.
- **Panes**: freeze below the header.
- **Auto-filter**: on.
- **Formulas**: summary counts are live formulas (COUNTIF / COUNTIFS), never hardcoded numbers.
- **Sheet names**: never include an apostrophe (it breaks COUNTIF references). Use "User Prayer
  Plans", not "User's Prayer Plan".
- **Before delivery**: recalculate with the xlsx skill's `recalc.py`, then render (LibreOffice →
  PDF → image) and look at it.

## Functional test cases workbook

**Sheet "Summary"**:
- Project metadata: Application URL, Environment, Tested as, Scope, Execution dates, Prepared by.
- A per-module table: Module | Test cases | Pass | Fail | Blocked | Not Run | Pass rate (executed)
  | Automation candidates.
- Pass rate = Pass ÷ (Pass + Fail + Blocked), formatted `0.0%`.

**Sheet "Test Cases"**, with these columns:

| Col | Header | Width | Notes |
|---|---|---|---|
| A | TC ID | 9 | `<MOD>-nn` |
| B | Module | 18 | |
| C | Feature | 16 | List & Navigation, Search, Filters, View & Details, Create, Edit, Status & Featured, Archive/Restore/Delete, Row Actions, Validation, Permissions |
| D | Requirement ID | 14 | `US-12`, `REQ-SUB-03`, or `Assumed` |
| E | Test Scenario | 34 | |
| F | Preconditions | 28 | |
| G | Test Steps | 52 | numbered, one per line |
| H | Test Data | 26 | `QA Test … DDMM` |
| I | Expected Result | 48 | |
| J | Priority | 9 | High / Medium / Low |
| K | Automation Candidate | 11 | Yes / No / Later |
| L | Status | 10 | dropdown: Pass, Fail, Blocked, Not Run |
| M | Actual Result | 52 | filled by tester |
| N | Defect / Remarks | 28 | defect ID, screenshot name, observation ID |

Status colours (conditional formatting):

| Status | Fill | Font |
|---|---|---|
| Pass | `C6EFCE` | `006100` |
| Fail | `FFC7CE` | `9C0006` |
| Blocked | `FFEB9C` | `9C5700` |
| Not Run | `EDEDED` | `404040` |

**Sheet "Traceability"**: Requirement ID | Requirement (short) | Source | Functional TCs | UAT
scenarios | Coverage (Covered / Partial / Not covered / Out of scope).

**Sheet "Defects"** (added by the tester): Defect ID (`DEF-nn`) | Title | Module | Severity | Priority
| Steps to reproduce | Expected | Actual | TC IDs | Screenshot | Status (Open / Fixed / Retest /
Closed).

**Sheet "Key Issues"** (consolidated workbook): failed cases grouped by root cause (`KI-n`):
- Issue | Severity | Modules affected | Failed TCs | Notes / suggested fix.
- Check that every Fail appears exactly once.

**Sheet "Observations"**: ID | Module | Area | Observation | Severity (High / Medium / Low / Info) |
Suggestion. Use observations for UX, wording, data-quality or consistency points that are not
outright failures.

## UAT workbook

Print setup on every sheet: landscape A4, fit to width.

**Sheet "Summary"**:
- Purpose of UAT in two lines.
- Counts by Business area and by QA Pre-check (formulas).
- Sign-off status.

**Sheet "How to Use"**:
- Steps for business testers.
- Meaning of each column.
- One worked example row, set out vertically as two columns (field, value).

**Sheet "UAT Scenarios"**: UAT ID | Business area | Module(s) | User story | Business flow |
Acceptance criteria | Priority | QA Pre-check | Known issue ref | Related functional TCs |
Requirement IDs, followed by yellow input cells (`FFF2CC`): Tester | Date | Result (Pass / Fail /
Blocked / Not tested) | Comments | Evidence.

QA Pre-check values:
- `Pending QA` (set by the Test Manager);
- `Ready`;
- `Ready – minor issue`;
- `At risk – known issue`;
- `Not verified by QA`.

**Sheet "Known Issues"**: KI ID | Issue | Severity | Affects UAT IDs | Workaround | Fix status
(Open / Fixed – retest / Closed).

**Sheet "Sign-off"**: Role | Name | Decision (Accept / Accept with conditions / Reject) | Date |
Signature | Conditions.

## Screenshot naming

- **Failures**: `02-test-execution/screenshots/failures/<Module>/<TC-ID>.png`, with a red caption
  banner (PIL, DejaVuSans-Bold) stating the TC ID and the failure in one line.
- **Manual**: `02-test-execution/screenshots/manual/NN_<screen>.png`, numbered in manual order.
