## TLDR
- The red **text** of the shared package (error messages, the required-field star, the "delete" button, the table's error message) is now a darker red, `#C8093B`, that passes the reading bar: 5.9:1 on white, 5.0:1 on the pink background (it was 3.78 and 3.23).
- Red **borders and outlines** keep today's brighter red. The delete button fills with the darker red on hover, so its white text is readable too.
- A new test computes the contrast from `tokens.css` and fails if red text ever drops under 4.5:1 or goes back to the old red. Built; waiting for the verifier.

## What I need from you
Nothing yet, the verifier runs first. After it: merge, because this repo has no merge bot.

## Decisions I made

| Confidence | Question | What I chose | Why | How to undo |
|---|---|---|---|---|
| low | The approved picture `sketch-bo-1226-d5.png` shows only the answer-page footer (buttons "העתק תשובות לצ'אט / הצג / נקה"), not the red text of card D5 | Committed it as given; built from the spec text ("where the picture and the text differ, the text wins") | Nothing in the picture to build from or compare to | Swap the file in `docs/sketches/` for the right crop |
| high | Should the danger-wash swatch also appear on the demo page? | Added `danger-wash` next to `danger` and `danger-ink`, plus one line "danger = borders · danger-ink = text" | The contrast is measured on it, so showing it helps read the change | Delete the swatch line in `docs/index.html` |
| high | The table's error state cannot be seen in `docs/table.html` (bug that was already there, see Claims) | For the picture only, the capture script inserts the exact markup the table code builds, styled by the package CSS | Fixing the bug is outside this task | None needed: the script is evidence only |

## Done
- `tokens.css` has `--pds-danger-ink: #C8093B` next to `--pds-danger`, with a note on which is for text and which for borders. VERIFIED (diff, `tokens.css:44-48`)
- All 5 rules that used the old red as text now use the new one; the delete button's hover fill uses it as background; borders and outlines unchanged. VERIFIED (`test_no_rule_sets_danger_as_text_colour` + `test_danger_button_hover_fill_uses_ink` pass; `forms.css` invalid border/outline still `--pds-danger`)
- New test `tests/test_danger_ink.py`: contrast on panel, bg, panel-2 and danger-wash, white on the hover fill, and no old-red text anywhere in the package. VERIFIED (`python -m pytest -o pythonpath=. -q tests/test_danger_ink.py tests/test_macros.py tests/test_table_module.py` → `24 passed`)
- `docs/index.html` shows the new colour; the outdated notes in `components.css` (header and danger button) are corrected. VERIFIED (screenshots below; diff)

## Next
- After merge, both apps pick this up on their next build (they track `@main`). Branch Ops: the verifier takes the picture of a form error with this branch installed locally.
- The table error-state bug (Claims) needs its own task.

## How to undo
- Revert this PR. Red text goes back to the old, paler red; no data and no settings involved. Apps get the old colour on their next build.

---

## Evidence
- Plan file: `docs/evidence/plt-626/plan.md`
- Postconditions:
  1. token + note → `pealton_design_system/static/tokens.css` lines 44-48
  2. text rules moved → `components.css` `.pds-btn--danger` (text + hover fill), `forms.css` `.pds-req` `.pds-error`, `tabulator.css` `.pds-table-state--error .pds-table-state__msg` `.pds-field-editor__msg`
  3. contrast test → `tests/test_danger_ink.py` (WCAG luminance computed in the test, no new dependency)
  4. demo page + notes → `docs/index.html` Semantic section; `components.css` lines 20-22 and 84-87
- Contrast, recomputed:

  | Background | New `#C8093B` | Old `#FB275D` |
  |---|---|---|
  | panel `#FFFFFF` | 5.90 | 3.78 |
  | bg `#F0F3FF` | 5.33 | 3.42 |
  | panel-2 `#F7F9FF` | 5.61 | 3.59 |
  | danger-wash `#FDE8EC` | 5.04 | 3.23 |
  | white text on the hover fill | 5.90 | 3.78 |

- Tests:
  - Red first, on main's CSS: `python -m pytest -o pythonpath=. -q tests/test_danger_ink.py` → `8 failed, 1 passed` (only the maths check passed; it listed the 5 old-red text rules)
  - Red proof with `--pds-danger-ink: #FB275D`: `5 failed, 4 passed`, e.g. `--pds-danger-ink #FB275D on --pds-panel #FFFFFF is 3.78:1, needs >= 4.5:1`, `on --pds-danger-wash #FDE8EC is 3.23:1`, `white on #FB275D is 3.78:1`
  - After the fix: `python -m pytest -o pythonpath=. -q tests/test_danger_ink.py tests/test_macros.py tests/test_table_module.py` → `24 passed in 0.15s`
  - New tests fail on revert: yes (the red-first run above is the reverted state)
  - Note: `-o pythonpath=.` makes pytest load this clone (the hook blocks a `PYTHONPATH=.` prefix). Proof that this clone was loaded: the usage test fails on main's CSS and passes on the branch.
- Area suite(s): no area map yet; ran the new file + neighbours `test_macros.py`, `test_table_module.py`
- Screenshots (Playwright, Chromium, 1280 px; script `docs/evidence/plt-626/capture.py before|after`, "before" taken with main's CSS checked out):

  | What | Before | After |
  |---|---|---|
  | Colour swatches | `before-index-swatches.png` | `after-index-swatches.png` |
  | Form error + required star | `before-index-form-error.png` | `after-index-form-error.png` |
  | Delete button | `before-index-buttons.png` | `after-index-buttons.png` |
  | Delete button, hover | `before-index-buttons-hover.png` | `after-index-buttons-hover.png` |
  | Whole demo page | `before-index-full.png` | `after-index-full.png` |
  | Table inline-edit message "שדה חובה" | `before-table-editor-msg.png` | `after-table-editor-msg.png` |
  | Table error message (inserted markup, see Decisions) | `before-table-error.png` | `after-table-error.png` |
  | Whole table page | `before-table-full.png` | `after-table-full.png` |

  All under `docs/evidence/plt-626/`. Compared with the approved sketch: the sketch shows no red text (see Decisions), so no visual comparison is possible.
- Full suite: run once by the verifier, not by this lane

## Claims
| Claim | Label | Where verified / why assumed |
|---|---|---|
| New red passes 4.5:1 on all four surfaces and under white text | VERIFIED | test + table above |
| No rule in the package uses the old red as text any more | VERIFIED | `test_no_rule_sets_danger_as_text_colour` scans every .css/.js/.html in `static/` and `templates/` |
| Borders and outlines still use `#FB275D` | VERIFIED | diff: `border-color` / `outline-color` lines untouched |
| The table's error/empty/loading overlay never appears in `docs/table.html` on main: after clicking "שגיאה + נסה שוב" there is no `.pds-table-overlay` element in the page | RISK | probe in Chromium: `{'overlay': False, ...}`, also on main's code. Cause ASSUMED: Tabulator rebuilds the table element after `pds-table.js` adds the overlay. Not caused by this change; apps using `showError()` may not show their error message at all. Needs its own task |
| `.pds-field-editor__notice--conflict` uses yellow `--pds-warn` text on the pink wash, which is hard to read | NOTE | not a `--pds-danger` text rule, so outside this task |
| Apps that write `color: var(--pds-danger)` in their own CSS keep the pale red | RISK | only the package's rules move; worth a grep in Branch Ops |
| Red text now looks darker than the red border of the delete button | NOTE | by design in the spec (text ink vs border red) |

## Out of scope (untouched)
- The value of `--pds-danger`, the pink wash and every other colour
- Pinning a version in the apps (PLT-623)
- Any change in the real-estate app or Branch Ops
- BACKLOG.md (not in this repo; the manager updates it)

## Verifier
<!-- filled by /verify-lane -->

🤖 Generated with [Claude Code](https://claude.com/claude-code)
