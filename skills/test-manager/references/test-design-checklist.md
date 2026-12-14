# Test design checklist (per module)

Use this to make sure each module gets consistent coverage. Skip items the module does not have.

## List / table screens

- [ ] List loads with the expected columns, default sort and entry count text.
- [ ] Tabs (Active / Archived / other) each load the right records.
- [ ] Search:
  - [ ] exact match;
  - [ ] partial match;
  - [ ] different case;
  - [ ] each searchable column (name, email, role, etc.);
  - [ ] no match shows the empty state.
- [ ] Search on the Archived tab returns only archived records.
- [ ] Each filter alone, then filters combined, then clearing the filters.
- [ ] Date range filter:
  - [ ] a normal range;
  - [ ] a single day;
  - [ ] a range with no data;
  - [ ] clearing the range.
- [ ] Sorting on every sortable column, ascending and descending. The rows must actually reorder,
      not just the arrow.
- [ ] Rows per page ("Show") and paging (next, previous, a numbered page, last page). Check the
      page numbers are correct on first load.
- [ ] Export: the file downloads, opens, and matches the filtered list. Usually manual.
- [ ] Each row action (⋮ menu), status switch, featured switch, and link in a cell.

## Create / edit forms

- [ ] The form opens with all expected fields, labels and help text.
- [ ] Required fields: saving with each one empty shows the error, and the other entered values are
      kept.
- [ ] Field rules from the documents: max length, numeric only, formats (email, phone, price),
      allowed file types and sizes.
- [ ] Dependent fields (e.g. Tags filtered by Category).
- [ ] Create succeeds, shows a success message, and the record appears in the list with the right
      values.
- [ ] Edit form pre-fills **every** saved value, including multi-selects, tags, files and rich text.
- [ ] Edit saves, and the list, detail view and edit form all show the new values.
- [ ] Cancel discards changes, and the cancel prompt wording is appropriate.
- [ ] Confirmation prompt wording matches the action (create vs update vs delete).
- [ ] AI or generate actions produce content, and regenerating replaces it.

## Status / lifecycle

- [ ] Activate / deactivate saves and has the documented effect elsewhere (e.g. an inactive category
      is hidden from forms, an inactive staff member cannot log in).
- [ ] Archive → appears in the Archived tab and is hidden from the active list / app.
- [ ] Restore → returns to the active list.
- [ ] Delete → permanently removed (opening its URL gives a 404). Check the warning when the record
      has linked data.

## Cross-screen consistency

- [ ] The same record shows the same values on the list, detail, edit form, related modules and
      dashboard.
- [ ] Counts (badges, totals, remarks count) update after changes without a reload.

## Permissions (when roles exist)

- [ ] A role with limited permissions sees only the allowed menu items and actions.
- [ ] Direct URL access to a forbidden page is blocked.

## Audit / logs (when present)

- [ ] Each create, update, archive and delete appears in the activity log with the user, time and
      before/after values.

## Negative and boundary cases (only where rules are documented)

- [ ] Boundary values (min, max, max+1).
- [ ] Invalid formats.
- [ ] Duplicate names, where uniqueness is expected.

## Typically manual-only (mark them, don't skip them)

- Media uploads (video, audio, images, CSV imports) when no sample file is available.
- Emails and SMS (password reset, invites).
- Payment provider actions (refund, cancel subscription): sandbox only, with explicit approval.
- Mobile app verification and store purchases.
- Downloads and exports.
- Login as a second user or role (needs credentials the user enters).
