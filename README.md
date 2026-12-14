# qa-team: an AI QA team for web applications

A Claude plugin that works like a small QA team. A Team Lead agent runs three specialist agents (Test Manager, Software Tester and Test Automation Engineer) in order, with a human checkpoint between roles. You give it a website plus user stories or a scope of work; it gives back a test plan, executed test cases with defects and screenshots, a user manual, and a Playwright automation framework.

I built it from 10+ years of running QA on client projects: it does the work a QA team does, in the order a QA team does it, and produces the deliverables a client actually asks for.

## How it works

```mermaid
flowchart LR
  IN[Website + user stories /<br/>scope of work / SRS] --> TL[Team Lead<br/>sets up the workspace,<br/>runs the roles in order]
  TL --> TM[Test Manager<br/>test plan, functional + UAT<br/>test cases, traceability]
  TM --> C1{Checkpoint<br/>you review}
  C1 --> ST[Software Tester<br/>runs cases in the browser,<br/>defects + screenshots,<br/>user manual]
  ST --> C2{Checkpoint<br/>you review}
  C2 --> TA[Test Automation Engineer<br/>Playwright + TypeScript<br/>Page Object Model framework]
  TA --> RUN[You run the tests]
  RUN -->|errors / results| TA
  TA --> REP[Automation execution report]
```

| Agent | What it produces |
|---|---|
| **Team Lead** (`qa-team`) | Project workspace, role hand-offs with a checkpoint after each, the final deliverable set |
| **Test Manager** | Test plan (.docx), functional test cases with requirements traceability (.xlsx), UAT plan and cases, clarification questions |
| **Software Tester** | Executed test cases, defects with failure screenshots, a consolidated results workbook, UAT pre-check, and a user manual with screenshots (.docx) |
| **Test Automation Engineer** | A Playwright + TypeScript framework organised by folder with the Page Object Model; fixes the errors you report from your runs; builds the Automation Execution Report (Excel + Word) from your results |

## Context engineering

Each agent gets its own instructions plus **reference files** it reads only when needed, so the context stays focused:
- Test Manager: deliverable formats and a test-design checklist (boundaries, negative paths, roles, notifications, data states).
- Software Tester: browser techniques for awkward UI (rich-text editors, hidden menus, custom dropdowns), deliverable formats, and a user-manual guide.
- Test Automation Engineer: a framework blueprint (folder layout, config, fixtures, auth setup, page objects), a quality checklist, a troubleshooting guide for common Playwright failures, and a Python script that builds the execution report from your results file.

The output of each role is the input of the next: test cases carry IDs that trace back to user stories, and the tester's results and defects feed the automation scope.

## Guardrails built in

- **You log in yourself.** The agents never type credentials. Automation reads them from `.env`, and only a `.env.example` with no values is generated.
- **Test data is labelled** (`QA Test … DDMM`) and cleaned up afterwards.
- **It asks before anything irreversible or external:** refunds, cancellations, emails, permanent deletes, anything on production.
- **Personal data is masked** in every screenshot.
- **You run the automation** on your own machine; the engineer never runs tests against your site unless you ask.

## How I know the output is good

- Every test case traces to a requirement through a traceability sheet, and gaps between the documents and the live site are logged as clarification questions.
- The automation engineer checks its code against a quality checklist graded by severity (no hardcoded secrets, stable locators, no hard waits, independent tests, assertions that check the expected outcome); Critical and Major items must be fixed before handing it over.
- The execution report is generated from the real results file, not written by hand.
- The checkpoint between roles is where I review, the same way I'd review a junior tester's work.

## Install

This repo is a Claude plugin. Add it to Claude Code or Claude with its plugin tools, then start with:
- "Start a QA project for https://… - here are the user stories" (whole team)
- "Test Manager: plan the tests for the Accounts module" (one role)
- "Automation engineer: this test fails, here is the error"

Requirements: browser tools (Claude's built-in browser or Claude in Chrome) for testing the site, and Node.js 18+ to run the Playwright framework.

## About me

John Emmanuel Lainez. 10+ years in software testing (functional testing and test strategy, mostly finance ERP), now building AI agent teams. See also [ai-hq-office](../../../ai-hq-office), the agent team I run in production for my content pages.
