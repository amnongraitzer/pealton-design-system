# PLT-626 — plan: `--pds-danger-ink`, a darker red for text

## Goal
Red **text** in the shared package becomes readable (WCAG AA, 4.5:1). Red
**borders, outlines and marks** keep today's `--pds-danger` (#FB275D).

## Files to touch
| File | Change |
|---|---|
| `pealton_design_system/static/tokens.css` | add `--pds-danger-ink: #C8093B` beside `--pds-danger`, one comment line: ink = text, danger = borders/outlines/marks |
| `pealton_design_system/static/components.css` | `.pds-btn--danger` text → ink; its hover fill → ink background (white text 5.9:1); border stays `--pds-danger`; correct the two outdated notes (header ~20, button ~85) |
| `pealton_design_system/static/forms.css` | `.pds-req` and `.pds-error` text → ink. Invalid border/outline stay `--pds-danger` |
| `pealton_design_system/static/tabulator.css` | `.pds-table-state--error .pds-table-state__msg` and `.pds-field-editor__msg` text → ink |
| `docs/index.html` | add a `danger-ink` swatch next to `danger`, with a one-line "text vs borders" caption |
| `tests/test_danger_ink.py` (NEW) | contrast + usage guard (below) |
| `docs/sketches/sketch-bo-1226-d5.png` (NEW) | approved picture, copied as given |
| `docs/evidence/plt-626/*` (NEW) | this plan, before/after screenshots, capture script, PR body |

## Test to add — `tests/test_danger_ink.py`
- Parses `tokens.css` `:root` custom properties (hex only, `#RGB`/`#RRGGBB`), computes WCAG 2.x
  relative luminance + contrast ratio in the test itself (no new dependency).
- Fails when `--pds-danger-ink` is under 4.5:1 on `--pds-panel`, `--pds-bg`, `--pds-panel-2`,
  `--pds-danger-wash` (one parametrised case each).
- Fails when white text on the `--pds-danger-ink` hover fill is under 4.5:1.
- Fails when any CSS/JS/HTML file in `static/` or `templates/` sets `color: var(--pds-danger…)`
  (plain `color`, not `border-color` / `outline-color` / `background-color`).
- Checks the danger button hover fill uses `--pds-danger-ink`.
- Red proof: run once with `--pds-danger-ink: #FB275D` → the contrast cases must fail
  (output recorded in the PR body), then restore.

## Order
1. Commit plan + sketch. 2. Add test → run → see it fail (token missing). 3. Implement. 4. Run
targeted + neighbour tests (`tests/`, small suite). 5. Screenshots `docs/index.html` and
`docs/table.html` before (main) / after (branch) with Playwright at 1280 px. 6. PR body, push, draft PR.

## Risks
- RISK: the darker red reads slightly different from Monday's pink-red; borders keep the brand red,
  so the button now has a darker text than its border (by design in the spec).
- RISK: apps that copy `color: var(--pds-danger)` in their own CSS are not fixed by this — only
  the package's rules move.
- NOTE: `.pds-field-editor__notice--conflict` uses `--pds-warn` text on the pink wash (low contrast);
  not a `--pds-danger` text rule, so out of scope — flagged only.

## Will NOT touch
- The value of `--pds-danger`, `--pds-danger-wash` or any other colour.
- Existing tests (locked), the two apps, version pinning (PLT-623), BACKLOG.md (not in this repo).
- Vendored Web Awesome files.
