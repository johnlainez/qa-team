# User manual guide

Build the manual with docx-js (read the docx skill first). Organise it around **business tasks from
the UAT scenarios**, not around screens.

## Structure

1. **Cover**:
   - app name, "Admin Panel User Manual" and a subtitle;
   - a details table: Application, Environment and capture date, Version (`1.0 (Draft for review)`),
     Based on (the UAT workbook), Prepared by;
   - a note that personal data has been masked.
2. **Contents**: a TOC field over Heading 1–2. Set `features: { updateFields: true }` so Word fills
   it in when the file is opened.
3. **Introduction**:
   - purpose;
   - a table of roles → typical tasks → chapters;
   - conventions (bold = on-screen label, ⋮ = row actions, callout colours, placeholders).
4. **Getting Started**:
   - log in;
   - dashboard (screenshot plus a table of its areas);
   - a navigation table (sidebar group → menu item → use it to…);
   - common list controls table (tabs, Show, Search, sort, paging, Export, status switch, ⋮,
     confirmation prompts);
   - profile and logout.
5. **One chapter per sidebar group** (e.g. Sales, Accounts, Content, Monitoring, Settings). For each
   module:
   - a one-paragraph intro and the list screenshot;
   - one H3 per task, written as a numbered step list, with screenshots of the form, dialog or menu;
   - callouts where useful;
   - a line "UAT scenarios covered: UAT-nn".
6. **Known Limitations**: Ref | Issue | Severity | Workaround, taken from Key Issues.
7. **Appendix A – Screenshots to add manually**: Figure | Screenshot needed | How to capture it.
8. **Appendix B – UAT cross-reference**: UAT ID | Business task | Manual section.

## Styling

- **Page and font**: A4 by default (US Letter when the user asks), 1" margins, Arial 10.5 pt.
- **Headings**: H1 navy `1F3864`, 17 pt, each starting on a new page. H2 accent `5A3FC0`, 13.5 pt.
  H3 dark grey, 11 pt. H2 and H3 use `keepNext`.
- **Header and footer**: header "<App> Admin Panel – User Manual", right-aligned, small and grey.
  Footer "Page X of Y", centred.
- **Lists**: steps use a numbered list. Create a **new numbering reference for each list** so it
  restarts at 1. Bullets use the bullet numbering config; never a literal "•".
- **Figures**:
  - centred image, about 600 px wide (smaller crops scaled ×1.25), with `keepNext`;
  - italic grey caption "Figure n – …";
  - always set `type: "png"` on ImageRun.
- **Callouts**: a one-cell table with a thick coloured left border and a light fill:
  - Note: blue `2E75B6` on `EEF3FB`;
  - Tip: green `4E8542` on `EEF7EE`;
  - Known issue (environment, date): orange `C55A11` on `FFF4E5`, always with a workaround.
- **Placeholders**: a one-cell table with dashed grey borders and fill `F2F2F2`, containing
  "[ SCREENSHOT TO BE ADDED ]" and a one-line capture instruction. Give it a figure number and
  caption like a real figure.
- **Tables**:
  - navy header row with white bold text and grey borders;
  - widths in DXA on the table (`columnWidths`) and on every cell, summing to 9026 for A4;
  - `ShadingType.CLEAR`.

## Writing style

- Write for the business user: imperative steps ("Click **Save** and confirm.").
- Use the exact on-screen labels, in bold.
- Explain what a feature is for in one sentence before the steps.
- Mention irreversible actions explicitly (e.g. "This cannot be undone").
- Keep known-issue notes factual. Users will read them, so give a workaround rather than blame.

## Verification

Convert to PDF with the docx skill's `soffice.py`, rasterise the pages (`pdftoppm -r 50`), make
contact sheets, and check:
- no broken images;
- numbered lists restart correctly;
- no figure is orphaned from its caption;
- tables fit the page;
- the page count is reasonable.
