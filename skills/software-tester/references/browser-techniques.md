# Browser techniques for admin panels

Lessons from testing Bootstrap / jQuery admin templates. Use real clicks first; fall back to these
when a widget does not respond or coordinates are unreliable.

## Reading state

- **Table rows**: `[...document.querySelectorAll('table tbody tr')].map(r => r.innerText)`.
- **DataTables entry count**: `document.querySelector('.dataTables_info, .dt-info').innerText`.
- **Open modals**: `[...document.querySelectorAll('.modal.show')].map(m => m.innerText)`.
- **SweetAlert2 dialog**: `document.querySelector('.swal2-container')?.innerText`.
- **Row action links**: `[...row.querySelectorAll('a[href]')].map(a => a.href)`. Navigating to a
  detail or edit URL directly is often more reliable than clicking.

## Driving widgets

| Widget | Technique |
|---|---|
| Row ⋮ dropdown | `row.querySelector('.dropdown-toggle').click()` |
| Links or buttons wired with jQuery delegation | `el.dispatchEvent(new MouseEvent('click', {bubbles: true}))`. Plain `.click()` or `$(el).trigger('click')` may not fire them. |
| DataTables toolbar buttons (e.g. "Add") | Dispatch the click on the inner `span`. |
| Bootstrap tabs | `bootstrap.Tab.getOrCreateInstance(tabEl).show()`, then `$($.fn.dataTable.tables(true)).DataTable().columns.adjust()` |
| Bootstrap modal / offcanvas close | `bootstrap.Modal.getInstance(el).hide()` / `bootstrap.Offcanvas.getInstance(el).hide()` |
| SweetAlert2 confirm / cancel | Click `.swal2-confirm` / `.swal2-cancel`. |
| Select2 | `$('#id').val(['1','2']).trigger('change')` |
| TinyMCE rich text | `tinymce.get('id').setContent('…'); tinymce.triggerSave();` Without `triggerSave`, the form posts an empty value and shows "field is required". |
| Dropzone upload | `Dropzone.forElement('#id').addFile(new File([blob], 'name.ext', {type}))`. This only works for small generated files (e.g. an SVG icon); real media is manual. |
| Accordion (permissions) | Dispatch a click on `.accordion-button`. |

Run checks with web-first waits: after an action, wait about 1.5–2.5 s and re-read state rather
than assuming success.

## Screenshots

- **Viewport**: emulating about 1280×850 shows the full desktop layout. Very large viewports are
  scaled down and the text becomes unreadable.
- **Clicking under emulation**: coordinate clicks can miss while a viewport is emulated. Use refs or
  JavaScript, or reset the viewport before clicking.
- **Stale screenshots**: when a screenshot looks out of date after a DOM change, take it again.
- **Wrong tab pane**: if a DataTables tab pane renders the wrong pane, re-show the intended tab with
  `bootstrap.Tab`, then adjust the columns.
- **Long forms**: take two shots, the top of the form and then the bottom after
  `window.scrollTo(0, document.body.scrollHeight)`.
- **Trim margins**: crop the empty right and bottom margins (pane background `#F7F7F9`) with PIL
  `ImageChops.difference`.
- **Reset**: always return the viewport to its default when finished.

### Masking script (run after every navigation, before the screenshot)

```js
window.__mask = () => {
  const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n, c = 0;
  while ((n = w.nextNode())) {
    let t = n.nodeValue;
    let u = t.replace(/[\w.+-]+@[\w-]+\.[\w.-]+/g, m => m[0] + '****@****.com')
             .replace(/\+\d[\d\s-]{9,}\d|\b\d{10,13}\b/g, '***-***-****')
             .replace(/\b(\d{1,3}\.){3}\d{1,3}\b/g, '***.***.***.***');
    if (/^\s*\d{6,13}\s*$/.test(u)) u = '***-***-****';   // phone-only cells
    if (u !== t) { n.nodeValue = u; c++; }
  }
  document.querySelectorAll('input').forEach(i => {
    if (/@/.test(i.value)) i.value = i.value[0] + '****@****.com';
    if (/^\+?\d[\d\s-]{9,}$/.test(i.value)) i.value = '***-***-****';
  });
  return c;
};
window.__mask();
```

Do not mask long numeric IDs (transaction IDs) or dates. The patterns above avoid them.

## Failure screenshot caption (PIL)

Add a 40 px red (`C00000`) banner at the top with white DejaVuSans-Bold 16 px text:
`<TC-ID> – FAIL: <one-line reason>`. Save it as PNG.
