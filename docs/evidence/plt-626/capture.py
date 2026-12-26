"""PLT-626 evidence: screenshot the red text on the demo pages at 1280 px.

Usage (from the repo root):  python docs/evidence/plt-626/capture.py before|after
Writes docs/evidence/plt-626/<label>-*.png. Opens the pages straight from disk
(file://), so no server is needed.
"""

import pathlib
import sys

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[3]
OUT = pathlib.Path(__file__).resolve().parent
VIEWPORT = {"width": 1280, "height": 900}

# Same DOM as pds-table.js renderError(): state box + message + retry button.
SAMPLE_ERROR_JS = """() => {
  const host = document.createElement('div');
  host.id = 'plt626-sample';
  host.className = 'pds-tabulator';
  host.style.cssText = 'padding:24px;background:var(--pds-panel);inline-size:420px';
  host.innerHTML = '<div class="pds-table-state pds-table-state--error">' +
    '<p class="pds-table-state__msg">טעינת הנתונים נכשלה</p>' +
    '<button type="button" class="pds-btn pds-btn--primary pds-table-retry">נסה שוב</button></div>';
  document.getElementById('demo-table').after(host);
}"""


def shot(page, selector, path):
    """Screenshot one element; skip quietly if it is not on the page."""
    el = page.locator(selector).first
    if el.count():
        el.scroll_into_view_if_needed()
        el.screenshot(path=str(path))
        print("wrote", path.name)
    else:
        print("missing", selector)


def capture_index(page, label):
    page.goto((ROOT / "docs" / "index.html").as_uri())
    page.wait_for_load_state("networkidle")
    page.screenshot(path=str(OUT / f"{label}-index-full.png"), full_page=True)
    print("wrote", f"{label}-index-full.png")
    shot(page, "h2:has-text('Semantic') + .grid", OUT / f"{label}-index-swatches.png")
    shot(page, ".demo-form", OUT / f"{label}-index-form-error.png")
    shot(page, "h2:has-text('Buttons') ~ .demo-row >> nth=0", OUT / f"{label}-index-buttons.png")
    page.hover(".pds-btn--danger")
    page.wait_for_timeout(300)
    shot(page, "h2:has-text('Buttons') ~ .demo-row >> nth=0", OUT / f"{label}-index-buttons-hover.png")


def capture_table(page, label):
    url = (ROOT / "docs" / "table.html").as_uri()
    # the table's error state, on a fresh page
    page.goto(url)
    page.wait_for_load_state("networkidle")
    page.click("#btn-error")
    page.wait_for_timeout(500)
    page.screenshot(path=str(OUT / f"{label}-table-full.png"), full_page=True)
    print("wrote", f"{label}-table-full.png")
    if not page.locator(".pds-table-state--error").count():
        # Pre-existing on main: the error overlay never reaches the page (see PR
        # notes). To still show the message colour, insert the exact markup
        # pds-table.js renderError() builds, styled only by the package CSS.
        print("error overlay absent -> inserting renderError() markup for the picture")
        page.evaluate(SAMPLE_ERROR_JS)
        shot(page, "#plt626-sample", OUT / f"{label}-table-error.png")
    else:
        shot(page, "#demo-table", OUT / f"{label}-table-error.png")
    # the inline editor's validation message: fresh page, open the first owner
    # cell, blank it, confirm
    page.goto(url)
    page.wait_for_load_state("networkidle")
    cell = page.locator(".tabulator-cell[tabulator-field='owner']").first
    if cell.count():
        cell.click()
        page.wait_for_timeout(200)
        control = page.locator(".pds-field-editor__control").first
        control.fill("")
        page.locator(".pds-field-editor__confirm").first.click()
        page.wait_for_timeout(300)
        shot(page, "#demo-table", OUT / f"{label}-table-editor-msg.png")


def main():
    label = sys.argv[1] if len(sys.argv) > 1 else "after"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport=VIEWPORT)
        capture_index(page, label)
        capture_table(page, label)
        browser.close()


if __name__ == "__main__":
    main()
