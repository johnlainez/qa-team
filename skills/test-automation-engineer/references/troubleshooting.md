# Troubleshooting the errors the user reports

Read the error text first. Use the screenshot and trace only when the text doesn't explain it.
Match the message against these patterns.

## Setup

| Symptom | Cause | Fix |
|---|---|---|
| `npm ERR! engine` / syntax errors in node_modules | Node too old | Install Node 18+ (LTS); delete `node_modules` and run `npm install` again |
| `Executable doesn't exist at …/ms-playwright/…` | Browsers not installed | `npx playwright install` (add `--with-deps` on Linux) |
| `Missing environment variable BASE_URL` (from `env.ts`) | No `.env`, or it is in the wrong folder | Copy `.env.example` to `.env` in the project root and fill it in |
| `Cannot find module '…'` | Missing dependency or wrong import path | Add the dependency to package.json, or fix the relative path / casing (macOS is case-insensitive, CI is not) |
| `error TS…` before tests run | Type error | Fix the code; keep `tsc --noEmit` passing |

## Auth / setup project

| Symptom | Cause | Fix |
|---|---|---|
| Setup test times out on `waitForURL('**/dashboard')` | Wrong credentials, a different post-login URL, a captcha, or 2FA | Ask the user to log in by hand with the same account and report where they land. Adjust the expected URL. Captcha or 2FA needs a test account without it, or a bypass on staging. |
| Every test lands on the login page | `storageState` expired or not used | Delete `.auth/` and re-run. Check the project uses `storageState` and depends on `setup`. |
| `ENOENT .auth/admin.json` | Setup project didn't run | Run the whole project, not only one spec with `--project=chromium --no-deps`. Or keep the dependency. |

## Locators

| Symptom | Cause | Fix |
|---|---|---|
| `strict mode violation: … resolved to N elements` | Locator too broad. Hidden DataTables copies, or the same label in a modal and the page. | Scope it to the container (`page.locator('.tab-pane.active')`, the row, the dialog), or use a more specific role or name. Don't just add `.first()`. |
| `waiting for getByRole(…)` then timeout | Wrong accessible name or role, element inside an iframe, or not rendered yet | Ask for the element's outerHTML. Check the role and name. Use `frameLocator` for iframes (e.g. TinyMCE). Wait for the triggering action (e.g. open the menu first). |
| `element is not visible` / `outside of the viewport` | Inside a closed dropdown or collapsed panel, or covered by an overlay | Open the parent first. Wait for the overlay to disappear (`await expect(overlay).toBeHidden()`). |
| `element is not enabled` | The button is disabled until the form is valid | Fill the required fields first. Assert `toBeEnabled()` before clicking. |
| `intercepts pointer events` | A toast, loader or modal backdrop covers the element | Wait for it to be hidden, or close it. Never `force: true` without a reason. |

## Timing and assertions

| Symptom | Cause | Fix |
|---|---|---|
| Passes alone, fails in the full run | Shared data, or order dependency | Make the data unique per test (builders) and remove cross-test state. Consider `test.describe.configure({ mode: 'serial' })` only for a truly sequential flow. |
| Passes on retry (flaky) | A race: asserting before the server responds or the table redraws | Assert on the final state with web-first assertions or `expect.poll`. Wait for the response with `page.waitForResponse(/api\/…/)`. |
| `toHaveText` got the old value | A DataTables redraw or debounce on search | Wait for the info text or row count to change. Don't sleep. |
| `Test timeout of 30000ms exceeded` | A slow environment or a stuck step | Find the step in the trace. Fix the wait. Raise `timeout` in the config only for a known-slow environment, and say so. |

## Data

| Symptom | Cause | Fix |
|---|---|---|
| `already exists` / duplicate errors | Fixed names, or cleanup missed after an earlier failed run | Use builders with unique suffixes. Make cleanup run in fixture teardown. Ask the user to delete leftover `QA Test` records once. |
| Leftover `QA Test` records after the run | Cleanup is not in teardown, or it fails silently | Move cleanup to the `cleanup` fixture. Log cleanup failures. |

## Application or environment (no code change)

- The page shows a server error (500), the wrong data, or a broken feature that the manual test
  also reproduces → **Application** defect. Confirm with the user, then tag it `@known-issue`.
- `net::ERR_NAME_NOT_RESOLVED`, `ECONNREFUSED`, `ERR_CONNECTION_TIMED_OUT`, 502/503 → **Environment**.
  Check `BASE_URL`, VPN and whether the site is up, then re-run.
- `ERR_CERT_*` on staging → set `ignoreHTTPSErrors: true` for that environment only, and only if
  the user agrees.

## Reading a trace the user sends

`npx playwright show-trace trace.zip` opens it on their machine. In the conversation, ask for:
- the step where it failed;
- the action log line;
- the screenshot at that step.

Don't ask them to send the whole `test-results/` folder.
