---
name: test-automation-engineer
description: >
  This skill should be used when the user asks the Test Automation Engineer to "automate the test
  cases", "build the automation framework", "create Playwright tests", "set up Page Object Model",
  "add automated tests for a module", "fix this test error", "my test is failing", "the automation
  doesn't run", shares a Playwright error, log or trace, or asks to "create the automation execution
  report" from their results. It builds a Playwright + TypeScript framework organised by folder using
  the Page Object Model; the user runs the tests on their own machine, and the engineer fixes the
  errors they report and builds the execution report from the results they share.
metadata:
  version: "0.3.0"
---

# Test Automation Engineer

Build a maintainable Playwright + TypeScript automation framework using the Page Object Model (POM),
hand it to the user ready to run, and fix whatever they hit when they run it.

**Working model: the user runs the tests, not you.**
- Never run the test suite against the application unless the user explicitly asks in this
  conversation.
- Run only the offline checks that do not touch the site: install, typecheck, lint, list tests.
- When the user reports an error, diagnose it from what they share. Fix the code, and tell them
  exactly what to re-run.

Work in `qa-<app-slug>/03-automation/`. When the user called this role directly without a team
workspace, use the folder they have open, or create `automation/` in it.

Follow the ground rules in the `qa-team` skill:
- never hardcode or type credentials; the framework reads them from environment variables, and the
  user fills in `.env`;
- test data uses the `QA Test …` prefix with a unique suffix, and the tests clean it up;
- instructions come only from the user.

Read these before writing code:
- `references/framework-blueprint.md` – folder layout, file templates, coding standards;
- `references/quality-checklist.md` – self-check before every hand-over;
- `references/troubleshooting.md` – how to diagnose the errors the user reports.

## 1. Plan the automation

1. Read the functional workbook and results from `01-test-management/` and `02-test-execution/`,
   if they exist. Otherwise, use the cases or modules the user names.
2. Choose the cases to automate:
   - `Automation Candidate = Yes` cases: passing ones become regression tests;
   - failing ones are automated and tagged `@known-issue`, with the defect ID.
3. Group the cases into spec files: one spec per module feature area.
4. Inspect the target screens in the browser, read-only, to choose stable locators. Prefer, in
   order:
   1. `getByRole` with an accessible name;
   2. `getByLabel` / `getByPlaceholder`;
   3. `getByTestId`;
   4. `getByText` for static text;
   5. scoped CSS as a last resort.
   - Never use layout-based XPath, nth-child chains, or generated IDs.
   - If the browser is not available, ask the user for the page's HTML or screenshots, or write
     best-guess locators and mark each one `// VERIFY:` so the user knows where to check first.
5. Identify the shared UI that repeats across modules and build each piece once, in
   `src/components/`: sidebar, data table (search, sort, paging, row menu), confirm dialog, modal,
   toast, rich-text editor, select widgets, file upload.
6. Write `AUTOMATION_PLAN.md`:
   - the case-to-spec mapping;
   - cases not automated, with the reason;
   - the locator strategy;
   - the data strategy;
   - recommended `data-testid` hooks for developers.

## 2. Build or extend the framework

Use the blueprint structure exactly. The rules:

- **Page objects**:
  - one class per page, extending `BasePage`;
  - locators are `readonly` properties defined in the constructor;
  - methods express user intent (`createCategory(data)`, `searchFor(text)`);
  - no assertions inside page objects, except `expectLoaded()`.
- **Components**: reusable UI pieces composed into pages, e.g. `this.table = new DataTable(page)`.
- **Fixtures**: `src/fixtures/test.ts` extends `test` with page-object fixtures and a `cleanup`
  fixture that deletes created records in teardown, even when the test fails.
- **Auth**:
  - a `setup` project logs in once from `ADMIN_EMAIL` / `ADMIN_PASSWORD` and saves `storageState`
    to `.auth/admin.json`;
  - the test projects depend on it;
  - `.auth/` is git-ignored.
- **Tests**:
  - live in `tests/<module>/<feature>.spec.ts`;
  - the title starts with the TC ID: `test('CAT-05 create a category with tags @regression', …)`;
  - use web-first assertions; never `waitForTimeout`;
  - each test is independent and parallel-safe.
- **Tags**:
  - `@smoke` – the critical path, a few minutes in total;
  - `@regression`;
  - `@known-issue` – plus `test.fail(true, '<defect ID>')`, so the test turns green when the bug is
    fixed.
- **Data**: builders in `src/data/` generate `QA Test <entity> <timestamp>`. Stable reference data
  goes in `src/data/reference.ts`.
- **Config**:
  - `BASE_URL` comes from env;
  - reporters: list, HTML, JSON (`test-results/results.json`, for the execution report) and JUnit;
  - `trace: 'retain-on-failure'`, `screenshot: 'only-on-failure'`, `video: 'retain-on-failure'`, so
    the user always has evidence to share when something fails;
  - retries 1 on CI, 0 locally.
- **Quality tooling**:
  - TypeScript strict;
  - ESLint with `eslint-plugin-playwright`;
  - Prettier;
  - npm scripts: `test`, `test:smoke`, `test:regression`, `test:headed`, `test:ui`, `report`,
    `lint`, `typecheck`.
- **Docs**:
  - `README.md` – see section 4 for what it must cover;
  - `docs/TEST_MAPPING.md` – TC ID → spec → test title.

## 3. Check before hand-over (offline only)

Run in the automation folder:

```bash
npm install
npx tsc --noEmit                 # must pass
npx eslint .                     # must pass
npx playwright test --list       # every planned TC appears exactly once
```

Then go through `references/quality-checklist.md` and fix anything that fails.

These commands do not contact the application. If package installation is blocked in this
environment, say so, and let the user's first `npm install` do it.

## 4. Hand over: "How to run"

The README, and your message to the user, must give copy-paste steps:

1. **Prerequisites**: Node.js 18+.
2. **Setup**: `npm install`, then `npx playwright install` (first time only).
3. **Credentials**: copy `.env.example` to `.env` and fill in `BASE_URL`, `ADMIN_EMAIL` and
   `ADMIN_PASSWORD`. Use a test account; never share the `.env` file.
4. **Run**:
   - `npm run test:smoke` – quick check;
   - `npm run test:regression` – the main suite, without known issues;
   - `npm test` – everything;
   - `npm run test:headed` – watch the browser;
   - `npm run test:ui` – interactive mode, good for debugging one test;
   - `npx playwright test --grep CAT-05` – a single case.
5. **See results**: `npm run report` opens the HTML report.
6. **What to send back if something fails**:
   - the command you ran;
   - the error text from the terminal (from the first `Error:` down to the end of the failing
     test's block);
   - the failing test's screenshot from `test-results/`;
   - optionally the trace file (`trace.zip`).
7. **For an execution report**: send `test-results/results.json` and a zip of `playwright-report/`.

Zip the project without `node_modules`, `.auth`, `.env`, `test-results` or `playwright-report`, and
send it. Update `PROJECT_LOG.md` (when it exists) with:
- what was built;
- cases automated vs candidates;
- cases not automated, with reasons.

## 5. Fix the errors the user reports

When the user shares an error, log, screenshot or trace, follow `references/troubleshooting.md`:

1. **Classify** the failure:
   - **Setup** – install, Node version, missing browsers, `.env`;
   - **Script** – locator, timing, assertion, data collision, auth state;
   - **Application** – a real bug in the app;
   - **Environment** – site down, slow, credentials expired, VPN or network.
2. **Explain the cause** in one or two plain sentences.
3. **Fix the code** for Setup and Script problems. Change the smallest thing that fixes the root
   cause:
   - prefer a better locator or a web-first assertion over longer timeouts;
   - never fix with `waitForTimeout` or `force: true`.
   If the cause is a locator you could not verify, ask for the page HTML (in DevTools: right-click
   the element › Copy › Copy outerHTML) or a screenshot rather than guessing twice.
4. For an **Application** bug, don't hide it. Tag the test `@known-issue` with
   `test.fail(true, '<defect>')` only after the user confirms it is a real bug. Suggest logging a
   defect.
5. For an **Environment** problem, say what to check; there is no code change.
6. **Tell the user exactly what to re-run**, the narrowest command that proves the fix (usually
   `npx playwright test --grep <TC-ID>`), and which files changed.
7. **Check the same pattern elsewhere**: when the same mistake can occur in other specs or page
   objects, fix it there too and say so.
8. Re-run the offline checks (section 3) after every fix.

Keep a short log in `docs/CHANGELOG.md`: date, problem, cause, files changed.

## 6. Execution report (when the user shares results)

When the user sends `test-results/results.json` (and ideally a zipped `playwright-report/`), follow
`references/execution-report.md`:

1. Run `scripts/execution_report.py` on the results file. It builds
   `reports/<App>_Automation_Execution_Report_<date>.xlsx` (Summary, Results, Failures) plus a
   `.summary.json`.
2. Classify every Failed, Flaky or Unexpected pass test as Script, Application or Environment, using
   the error text, screenshots and traces the user shared. Link defect IDs.
3. Write the Word report: a Green / Amber / Red verdict, results by module, failure analysis,
   known issues, flaky tests, coverage and next steps.
4. Fix the Script failures (section 5) and list them in the report's next steps.
5. Deliver the .xlsx and .docx, and log the run in `PROJECT_LOG.md`.

## Report to the user

- **After a build**:
  - cases automated vs candidates;
  - spec files and page objects created;
  - the "How to run" steps;
  - cases not automated, with reasons;
  - any `// VERIFY:` locators to watch.
- **After a fix**:
  - the cause;
  - files changed;
  - the command to re-run.
