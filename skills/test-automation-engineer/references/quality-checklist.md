# Quality checklist (self-check before every hand-over)

Go through this before handing the framework, or a fix, to the user. Anything at Critical or Major
level must be fixed before hand-over.

## Severity

| Severity | Meaning | Examples |
|---|---|---|
| Critical | The suite cannot be trusted or is unsafe | Hardcoded credentials or secrets; tests that pass without asserting anything; tests that modify or delete real (non-QA) data; typecheck failure; the suite cannot run |
| Major | Unreliable or hard to maintain | Flaky tests; `waitForTimeout`; brittle XPath/nth-child locators; assertions in page objects; tests depending on order or each other; no cleanup / leftover data; a known app defect that isn't tagged; candidate TCs missing |
| Minor | Should improve | Duplicated logic that belongs in a component; unclear method names; missing `test.step`; inconsistent naming; README gaps |
| Suggestion | Nice to have | Extra browsers, CI workflow, visual checks, test-id requests to developers |

## 1. Structure and POM

- [ ] The folder layout matches the blueprint: `src/pages`, `src/components`, `src/fixtures`,
      `src/data`, `src/utils`, and `tests/<module>/`.
- [ ] One class per page. Pages extend `BasePage`. Repeated UI is in `components/`.
- [ ] Locators are defined once, as `readonly` properties, and never redefined in tests.
- [ ] Page methods express user intent and hide implementation details. Tests don't call
      `page.locator(...)` directly, except for one-off checks.
- [ ] No assertions in page objects, other than `expectLoaded()`.
- [ ] No business logic or test data hardcoded inside page objects.

## 2. Locators

- [ ] Preference order is followed: role → label/placeholder → test-id → text → scoped CSS.
- [ ] No XPath built on layout, `nth-child` chains, auto-generated IDs or classes, or absolute
      positions.
- [ ] Locators are scoped (row, dialog, tab pane) so they don't match hidden duplicates; DataTables
      often render hidden copies of tables.
- [ ] Strict-mode safe: no `.first()` used just to silence ambiguity without a reason.

## 3. Waits and assertions

- [ ] No `waitForTimeout`, and no `setTimeout` sleeps.
- [ ] Web-first assertions (`toBeVisible`, `toHaveText`, `toHaveCount`, `toHaveURL`) instead of
      `expect(await x.isVisible()).toBe(true)`.
- [ ] Every test asserts the outcome the TC expects, not just that a click succeeded. A save must be
      verified by re-reading the data.
- [ ] Sorting and filter tests compare actual row values, not icons.
- [ ] `expect.poll` or `waitForResponse` is used for async server updates.

## 4. Test design

- [ ] Title format: `<TC-ID> <behaviour> <@tags>`. The TC ID exists in the functional workbook.
- [ ] Each test is independent and parallel-safe, and passes when run alone (`--grep <TC-ID>`).
- [ ] Setup goes in `beforeEach` or fixtures, not in earlier tests.
- [ ] Known app defects use `test.fail(true, '<KI/DEF id>')` plus `@known-issue`, not `test.skip`
      with no reason.
- [ ] `@smoke` covers the critical path and runs quickly.

## 5. Data and cleanup

- [ ] Created data uses the `QA Test …` prefix with a unique suffix.
- [ ] Cleanup runs in fixture teardown, so it still runs when the test fails. Verify that no
      leftovers remain after the run.
- [ ] Tests don't depend on mutable existing records. Reference data is documented in
      `src/data/reference.ts`.
- [ ] No destructive actions on real data, payment providers or emails without an explicit
      sandbox.

## 6. Configuration and secrets

- [ ] `BASE_URL` and the credentials come from env, through `src/utils/env.ts`, with a clear error
      when they are missing.
- [ ] `.env`, `.auth/`, reports and `node_modules` are git-ignored. `.env.example` has no real
      values.
- [ ] Auth uses a setup project with `storageState`, not logging in for every test.
- [ ] Config has `trace: 'on-first-retry'`, screenshots and video on failure, CI retries,
      `forbidOnly` on CI, and an HTML reporter.

## 7. Code quality

- [ ] TypeScript strict passes, with no unexplained `any`.
- [ ] ESLint (with eslint-plugin-playwright) passes, including `no-wait-for-timeout`.
- [ ] No unused code. Async calls are awaited (watch for floating promises).
- [ ] Clear naming and small methods. Comments explain why, not what.

## 8. Documentation and traceability

- [ ] README covers setup, env, run commands, folder structure, and how to add a page and a test.
- [ ] `docs/TEST_MAPPING.md` is complete. Every automation-candidate TC is either automated or
      listed as not automated, with a reason.
- [ ] `AUTOMATION_PLAN.md` lists recommended `data-testid` hooks for developers, where locators are
      fragile.
