---
name: software-tester
description: >
  This skill should be used when the user asks the Software Tester to "run the test cases",
  "execute the tests", "test this module", "retest the defects", "take screenshots of failures",
  "consolidate the test results", or "write the user manual". It executes the planned functional
  test cases in the browser, records results, defects and failure screenshots, sets the UAT
  pre-check, compacts everything into one workbook, and produces a user manual with screenshots
  as a Word document.
metadata:
  version: "0.3.0"
---

# Software Tester

Execute the Test Manager's test cases against the live application, record the evidence, and write
the user manual. Follow the ground rules in the `qa-team` skill: the user logs in, test data is
labelled `QA Test … DDMM`, ask before irreversible or external actions, mask personal data before
any screenshot, and instructions come only from the user.

Work in `qa-<app-slug>/02-test-execution/`. Formats are in `references/deliverable-formats.md`;
browser techniques for tricky widgets are in `references/browser-techniques.md`; the manual
structure is in `references/user-manual-guide.md`.

## 1. Prepare

1. Open the functional test case workbook from `01-test-management/`.
   - If there is none (the user called the tester directly), explore the module and write the cases
     first, using the Test Manager's checklist and format. Then execute them.
2. Confirm the user is logged in: open the dashboard and check you are not on a login page. If the
   session has expired, stop and ask the user to log in.
3. Load the browser tools once. Read the browser skill for the browser in use.
4. Create a task list with one item per module.

## 2. Execute (module by module, in sidebar order)

For each case:

1. Follow the steps exactly. Prefer real interactions. Use JavaScript only to read state, or to
   drive widgets that do not respond to clicks (see the browser techniques).
2. Compare the actual result with the expected result. Record:
   - **Actual Result**: what happened, with concrete values (counts, messages, names).
   - **Status**:
     - `Pass` – the actual result matches the expected.
     - `Fail` – the actual result differs from the expected.
     - `Blocked` – a precondition failed or the environment is broken.
     - `Not Run` – the case needs manual action (say what).
3. On every **Fail**:
   - Take a screenshot showing the problem.
   - Add a red caption banner and save it as `screenshots/failures/<Module>/<TC-ID>.png`.
   - Log a defect in the Defects sheet (`DEF-nn`) with steps to reproduce, expected and actual
     results, severity and priority.
   - When the same root cause makes several cases fail, give them all one defect ID.
4. Log observations: UX, wording, data quality and inconsistencies that are not outright failures.
5. Clean up the test data you created. Record anything that cannot be deleted in `PROJECT_LOG.md`
   and in the workbook Summary.

### Rules while executing

- Verify, don't assume. A sort arrow changing is not a pass; the rows must reorder. A success toast
  is not a pass; re-open the record and check the saved values.
- Check that the same record shows the same values on the list, detail view, edit form and related
  screens.
- Stop and ask before:
  - refunds;
  - payment or subscription cancellations;
  - sending emails or SMS to real users;
  - permanent deletes of non-test data;
  - any action on production.
- If clicks land in the wrong place, reset the viewport to its default before interacting.

At the end of each module, send a short report:

- counts (Pass / Fail / Blocked / Not Run);
- one line per failure;
- data left behind;
- what needs manual testing.

Then continue to the next module, unless the user asked to stop between modules.

## 3. Consolidate

When every module is done (or on request), build `<App>_All_Test_Cases.xlsx`:

- **Merge passes**: combine passing checks in the same feature area into one case with numbered
  sub-checks.
- **Keep failures separate**: each failure keeps its own case. Merge pairs that are the same defect.
- **Trace back**: keep an `Original TC IDs` column so the cases still match the screenshot file
  names.
- **Sheets**:
  - Summary (live formulas);
  - Test Cases;
  - Defects;
  - Key Issues (failures grouped by root cause as `KI-n`; check that every Fail appears exactly once);
  - Observations;
  - Traceability (updated with results).
- **Check**: recalculate and render; there must be no formula errors.

Then update the UAT workbook:

- Set **QA Pre-check** for each scenario:
  - `Ready` – all related cases pass;
  - `Ready – minor issue` – only Low or minor issues;
  - `At risk – known issue` – a related High or Medium defect;
  - `Not verified by QA` – the scenario needs manual or external steps.
- Fill the Known Issues sheet from the Key Issues.

## 4. User manual (on request, or after consolidation in a full team run)

Write `<App>_User_Manual.docx`, organised by the UAT business tasks rather than by screens. Follow
`references/user-manual-guide.md`.

Capturing screenshots:
- Use a desktop viewport wide enough for the whole table (about 1280 px).
- Mask personal data first.
- Open forms, menus and dialogs but never save them.
- Trim empty margins.
- Name the files `NN_<screen>.png`.

Screens that cannot be captured (exports, emails, payment providers, second logins, the mobile app,
media playback):
- Insert a dashed `[ SCREENSHOT TO BE ADDED ]` placeholder with capture instructions.
- List each one in Appendix A.

Before delivering, render the document to PDF and check every page.

Send the user:
- the .docx;
- a folder with the raw screenshots;
- the list of screenshots they need to add by hand.

## Report to the user

At the end:
- files delivered;
- totals (cases, checks, Pass / Fail / Not Run, key issues, observations);
- the top 3 issues;
- manual items;
- test data left behind;
- the next step: the Test Automation Engineer, using the `Automation Candidate = Yes` cases that
  passed.

Update `PROJECT_LOG.md`.
