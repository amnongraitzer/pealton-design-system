# Table Behaviour Contract (Epic 3 / PLT-079)

This is the single written behaviour contract for Epic 3 — the rollout of the
DS `pds-table` (Tabulator) component across every Pealton HR table surface.

It draws **only** on the normative sources gathered for issue #5 / PLT-079:

- Source A — the PLT-077 epic, Amnon's grill-me decisions (2026-07-19, all
  confirmed).
- Source B — current `console.js` behaviour (pealton-hr-platform app), which
  documents what already exists today and must be preserved or explicitly
  replaced.

Every behaviour statement below is phrased **GIVEN / WHEN / THEN** and is
individually spot-checkable — an implementer should be able to read one
bullet, build one test case, and know whether it passes.

**Scope note:** the real-estate app's tables are **out of scope** — they are
future adopters only, not covered by this contract.

> ✅ **RECONCILED TO AS-BUILT — 2026-07-26 (PLT-089, Epic 3 close).**
> Adoption tasks PLT-080..088 have all landed, and this document has been
> checked against `pealton-hr-platform@main` rather than against intent. Where
> the build diverged from the contract, the section says so inline (marked
> ⚠️ **SUPERSEDED** or ✅ **DONE**) and the reason is in the Changelog — nothing
> was silently rewritten to match. The largest divergence is structural: **Epic
> 5 deleted four of the eight table surfaces this contract was written around**,
> folding them into the console SPA. See §Table inventory.
>
> Source B below ("current `console.js` behaviour") describes the system as of
> 2026-07-19 and is now **historical** in places; the inventory and the
> inline markers are authoritative for what exists today.

**Rendering safety (cross-cutting, applies to every section below):**

- GIVEN a table cell renders candidate text (name, role, notes, branch names,
  or any field sourced from external email/ingest), WHEN a formatter produces
  cell HTML, THEN that text is **HTML-escaped** before insertion — a Tabulator
  formatter that returns a string inserts it as HTML, so every value (not only
  chips/phones) is escaped. This upholds the project security posture (macros
  and formatters HTML-escape all text; no unescaped external data reaches the
  DOM), and is a mandatory acceptance check for every adoption task.

---

## States

- GIVEN a table is fetching its first page of data, WHEN no rows have arrived
  yet, THEN the table shows a loading **skeleton** in place of rows.
- GIVEN a table's query returns zero rows, WHEN the empty state renders, THEN
  it shows **per-view copy** (the empty message is specific to that view, not
  a generic "no data").
- GIVEN a table request fails, WHEN the error state renders, THEN it shows a
  **retry affordance** the user can activate to re-run the request.
- GIVEN progressive loading is in flight (more rows are being fetched below
  the current scroll position), WHEN the user is scrolled near the loaded
  edge, THEN the table shows a **partial** / in-flight indicator rather than
  looking finished.

## Keyboard

- GIVEN a table has focus, WHEN the user presses the arrow keys, THEN row
  focus moves up/down between rows (row focus/arrow movement).
- GIVEN a row has focus, WHEN the user presses **Enter**, THEN the detail
  drawer opens for that row.
- GIVEN a row is clicked with the pointer, WHEN the click lands on the row
  body, THEN the detail drawer opens; WHEN the click lands on the **row-select
  checkbox** or an in-row **action button** (e.g. the assign button), THEN the
  drawer does **NOT** open — the control's own action fires instead (existing
  console.js suppression rule, carried forward).
- GIVEN any open drawer or inline-edit control, WHEN the user presses **Esc**,
  THEN the control closes/cancels without committing a change (Esc rules
  apply uniformly to drawer and inline edit).
- GIVEN an inline-edit field is active, WHEN the user presses **Enter**, THEN
  the field commits (equivalent to clicking ✓); WHEN the user presses **Esc**,
  THEN the field cancels (equivalent to clicking ✕).

## Selection

- GIVEN rows are selected, WHEN more rows load progressively (scroll-triggered
  fetch), THEN the existing selection **persists** — previously selected rows
  stay selected.
- GIVEN rows are selected, WHEN the user changes a filter or search term such
  that some selected rows are no longer visible, THEN the selection
  **persists across the filter/search change** — hidden rows stay selected.
- GIVEN one or more rows are selected (including rows now hidden by
  filter/search or not yet scrolled into view), WHEN the selection bar
  renders, THEN it shows **"N נבחרו"** (N selected) counting the FULL
  selection, not just the currently visible rows.
- GIVEN the selection bar is showing, WHEN the user activates the clear
  affordance, THEN the full selection is cleared (today's console.js basis:
  `deselectRow()`).
- GIVEN a bulk action is triggered, WHEN it executes, THEN it applies to the
  **full selection** — never only the rows currently visible/rendered.
- GIVEN the consumer passed `selectOnRowClick: false`, WHEN the user clicks a
  row anywhere outside the selection column, THEN the row is **not** selected —
  only the checkbox toggles selection (Tabulator `selectableRows: "highlight"`;
  rows stay API-selectable so persistence/bulk behaviour above is unchanged).
  Default is `true` (row click toggles), preserving existing consumers.
- **Today's basis (kept, extended):** console.js selection is built on
  Tabulator `selectableRows` + a `rowSelection` column; `getSelectedData()`
  reads `application_id`s; the bulk bar is shown only while rows are selected
  via a `rowSelectionChanged → refreshBulkBar` listener. This contract keeps
  that mechanism and extends it to persist across progressive loads and
  filter/search changes (which the once-load-only current model does not yet
  need to handle).

## Inline edit

Inline-editable fields: **`stage`**, **`owner`**, **`role_title`**.

- GIVEN a field is inline-editable, WHEN the user edits it either inline in
  the table OR in the drawer, THEN the SAME commit grammar applies in both
  places: an explicit **✓ confirm / ✕ cancel**, per field (not per row, not
  per form) — inline and drawer share ONE grammar.
- GIVEN a field commit is in flight, WHEN the request is pending, THEN the
  control shows a **busy state in place** (in-control busy indicator, not a
  full-table spinner).
- GIVEN a field commit succeeds, WHEN the response returns, THEN the UI
  **waits for the server response before updating** (wait-not-optimistic) —
  **EXCEPT** for `stage`, which is the one documented exception below.
- GIVEN the `stage` field is changed via the drawer, WHEN the change is
  submitted (`onStageChange → POST /stage`), THEN the table's stage column is
  updated **optimistically** via `table.updateData` **without a full reload**
  — this existing optimistic sync is explicitly **kept and documented**, not
  replaced by wait-not-optimistic.
- GIVEN a background refresh occurs silently (e.g. a poll or a sibling
  update), WHEN an edit form (inline or drawer) is currently open with
  unsaved keystrokes, THEN the refresh must **NOT** yank the open edit form
  out from under the user mid-typing (existing console.js rule, carried
  forward).
- **Today's basis:** `owner` = "take ownership" (`onTakeOwner → POST /owner`)
  is wait-not-optimistic already. Record edit (`enterRecordEdit`/
  `exitRecordEdit → POST /fields`) is a per-field edit form; the mid-typing
  protection above applies to it directly.

## Bulk actions

The bulk bar exposes exactly **4 actions**:

1. **branch-add** (exists today)
2. **stage-change** (new)
3. **take-ownership** (new)
4. **branch-remove** (new, destructive)

- GIVEN the bulk bar is visible, WHEN the user activates **branch-add**, THEN
  it behaves as it does today: **add-only**, reporting a three-outcome result
  — `added` / `already` / `skipped` — where "already linked" is treated as
  the requested end-state, NOT a failure.
- GIVEN the bulk bar is visible, WHEN the user activates **branch-remove**,
  THEN it is treated as the **new destructive action**, gated by the confirm
  ladder (see Confirm ladder below; adoption tied to PLT-085/086 in the Table
  inventory).
- GIVEN any bulk/multi-item action executes, WHEN the server responds, THEN
  per-item outcomes are reported as one of **done / already / skipped /
  failed**.
- GIVEN a bulk action partially fails, WHEN the outcome report renders, THEN
  **failed** items **keep their rows selected** (so the user can retry just
  the failures) — items in `done`/`already`/`skipped` states are not forced
  to stay selected.
- **Generalization note:** this done/already/skipped/failed pattern
  generalizes the existing bulk-add three-outcome pattern
  (`added_ids`/`already_ids`/`skipped_ids`) from console.js's `onBulkAdd`,
  extended with a `failed` outcome for the new destructive/multi-field
  actions.

### As-built additions (PLT-086, verified by the PLT-089 audit 2026-07-26)

Everything above shipped as written. Four things the contract did not
anticipate, recorded here so the next reader is not surprised:

- **A fifth outcome for branch-remove: `unassigned_ids`.** A SUBSET of `done`,
  listing candidates whose **last** branch this call removed — they fell back to
  the לשיוך queue. The UI reports it as its own phrase (`חזרו לשיוך N`), because
  falling out of every branch is a materially different consequence from an
  ordinary co-branch detach. Every bucket is reported SEPARATELY; none are
  summed.
- **A hard selection cap.** The endpoints reject more than `BULK_BRANCH_CAP`
  (100) ids as a whole-request 400. The bar mirrors the cap client-side:
  above it every action is disabled with a message naming the limit, while
  "clear selection" stays enabled so the bar can never become a trap.
- **Actions are serialized.** Only one bulk action may be pending at a time —
  the lock is taken before its confirm dialog opens. Without it, a second
  dialog stacked another listener set on the same OK button (one click firing
  both actions) and the two responses raced to overwrite the selection.
- **Inactive branches are listed but not addable.** One picker serves both
  branch actions, so it must include closed branches for REMOVE to reach them;
  the ADD path refuses an inactive target client-side rather than spending a
  round-trip on a known 4xx.

## Assign

Assign has **three distinct semantics** depending on the table — they are not
interchangeable:

- GIVEN the **candidate pool** (surface 1, in any of its three views), WHEN a
  user assigns, THEN it is a **candidate → branch** link: multi-select, **UI max
  4** branches (extra options disabled once 4 are picked), **ACTIVE branches
  only** (the endpoint rejects inactive targets), and today scoped to
  **UNASSIGNED candidates** only.
  - **As-built basis (PLT-089, 2026-07-26):** `POST /api/candidates/{id}/assign`,
    a JSON call made in-console. It reuses the **same assign transaction** the
    old form flow used — no new write path, no fork.
  - ⚠️ **SUPERSEDED:** the original basis was
    `openAssign`/`enforceMaxFour`/`submitAssign` → `POST /hil/assign`, where a
    303 (read via `redirect:"manual"`) meant success. Epic 5 (PLT-100) deleted
    `/hil` and its form POST; there is no redirect-as-success path left.
- GIVEN the **admin-users** table (surface 4), WHEN a user assigns, THEN it is a
  **user → role + branches** assignment — a different shape than
  candidate→branch, not to be confused with it.
- GIVEN a **merge** table (surfaces 2–3), WHEN a user acts on a row, THEN that
  action is a **person-pair merge decision**, NOT an assign — bulk actions stay
  **OFF** for the merge surfaces (no bulk bar there). Still true as built: the
  bulk bar is markup inside the candidate-pool view only.

## Progressive loading + server search

- GIVEN a table view loads, WHEN the user scrolls, THEN there is **NO
  pagination** — rows load via **progressive scroll loading** instead.
- GIVEN the user searches or filters, WHEN the query changes, THEN
  search/filter is executed **server-side** (not client in-memory), so
  off-page/off-screen candidates stay findable.
- GIVEN counts are displayed (e.g. per-stage totals), WHEN they render, THEN
  they come from a **dedicated exact-counts endpoint**
  (`/api/candidates/counts`, PLT-082) rather than being derived client-side.
- ✅ **Replacement DONE (PLT-089 verified, 2026-07-26).** This section was
  written in the future tense while the operator pool still loaded once
  client-side with counts derived in memory. That replacement has shipped:
  PLT-082 (server cursor + server search/filter + `/api/candidates/counts`) and
  PLT-083 (console client wiring). The operator pool now loads page by page via
  `GET /api/candidates?limit=&cursor=`, the sidebar view and the global search
  box query the server over the whole pool, and sidebar counts come from the
  exact-counts endpoint.
- ⚠️ **One carve-out, as built:** the **מטה / HQ track is still a single
  full-pool load**, not progressive. It is small and hr/admin-only, and the
  counts endpoint has no mgmt total. Deliberate, and load-bearing if that track
  ever grows.
- Hunt (`POST /api/hunt`) was already server-ranked and is unaffected.

## Concurrency

- GIVEN a user submits a write to a row, WHEN the request is sent, THEN it
  carries the row's `updated_at` value.
- GIVEN the server detects the row's `updated_at` is stale (someone else
  wrote to it first), WHEN it rejects the write, THEN it returns **409**,
  the row **refreshes** to the latest server state, and an **inline notice**
  tells the user to re-apply their change.
- GIVEN a stale write is rejected, WHEN the row refreshes, THEN there is
  **no silent overwrite** — the user's rejected change is never silently
  discarded without the inline notice, and the server's data is never
  silently overwritten by the stale client write.

## Confirm ladder

Three rungs, by destructiveness:

1. **Normal edit** → explicit **✓ / ✕** (see Inline edit).
2. **Destructive single-row action** → a **confirm dialog**.
3. **Destructive bulk action** (`branch-remove`, terminal-negative `stage`
   changes) → a dialog that shows the **exact count** of affected rows AND
   requires **typed-count confirmation** (the user types the number to
   proceed) before the action executes.

- GIVEN a normal (non-destructive) edit, WHEN the user commits it, THEN it
  takes effect on the explicit **✓** with no extra dialog (rung 1).
- GIVEN a destructive **single-row** action, WHEN the user triggers it, THEN a
  **confirm dialog** appears and the action executes only on confirm (rung 2).
- GIVEN a destructive bulk action targets N rows, WHEN the confirm dialog
  opens, THEN it displays the exact count N and blocks submission until the
  user types N to confirm (rung 3).

---

## Table inventory (adopt/exempt)

**AS BUILT, verified against `pealton-hr-platform@main` on 2026-07-26 (PLT-089).**
The original inventory described 8 surfaces spread over standalone pages. Epic 5
(PLT-098..104) then folded four of those pages into the console SPA and
**deleted** them, so the real surface count is **5**, not 8. Surfaces are
identified by host template + DOM id, because four of them now share one page.

| # | Surface (template → DOM id) | Kind | Adopted by | Status |
|---|---|---|---|---|
| 1 | `console.html` → `#candidates-table` | candidate pool — full CRUD, inline edit, assign, bulk bar | PLT-084 (#94) | adopted |
| 2 | `console.html` → `#merge-pairs-table` | suspected-identical person PAIRS | PLT-088 (#79), moved in-console by PLT-102 (#88) | adopted |
| 3 | `console.html` → `#merge-dups-table` | suspected-duplicate APPLICATIONS | PLT-088 (#79), moved in-console by PLT-102 (#88) | adopted |
| 4 | `console.html` → `#admin-users-table` | user → role + branches | PLT-088 (#79), moved in-console by PLT-103 (#90) | adopted |
| 5 | `branch_view.html` → `#branch-table` | per-branch read-mostly operator pool | PLT-087 (#78) | adopted |

**Exemptions: none.** `grep -rn '<table' app/templates/` returns **0 hits** — no
surface renders a hand-rolled table. The two remaining non-table templates
(`erase_confirm.html`, `views_index.html`) carry no tabular data at all.

### One table element, three views (surface 1)
`#candidates-table` is a SINGLE mount that the sidebar switches between three
feeds — the operator pool / a branch, the **לשיוך** unassigned queue, and the
**מטה** HQ track. The original inventory listed "console (operator track)" and
"console (מטה / mgmt track)" as two surfaces; they are one component with a view
switch, so they are one row here. Selection state and the bulk bar are shared
across those views by design (see §Selection).

### Where the four deleted pages went
| Deleted page (Epic 5) | Its table now lives at |
|---|---|
| `hil_queue.html` (`GET /hil` → 404) | surface 1, the לשיוך view |
| `mgmt_track.html` (`GET /views/mgmt` → 404) | surface 1, the מטה view |
| `merge_queue.html` (`GET /merge` → 404) | surfaces 2 + 3 |
| `admin_users.html` (`GET /admin/users` → 404) | surface 4 |

`branch_view.html` survived: it is reached from `/views`, links back, and is a
documented non-dead-end (Epic 5 NAV-AUDIT EXEMPTIONS #3). The PLT-077 decision to
KEEP legacy pages and have them adopt `pds-table` — accepting Tabulator's 433 KB
on a trivial read-only page — was therefore **partly superseded** by Epic 5,
which retired four of the five instead. That cost is now paid on one page, not
five.

Related implementation tasks (traceability, not adoption targets): PLT-080
pds-table core · PLT-081 inline-edit module · PLT-082 server progressive-load +
search + counts · PLT-083 console client wiring · PLT-085 bulk endpoints ·
PLT-086 bulk bar UI · **PLT-089** this close-out audit.

## Changelog

| Date | Change |
|---|---|
| 2026-07-26 | **PLT-089 close-out — reconciled to as-built.** Four deviations recorded, none silently rewritten: (1) the inventory drops from 8 surfaces to 5, because Epic 5 deleted four standalone pages after this contract was written; (2) the two "console" rows collapse to one, since operator/לשיוך/מטה are three views over one table element; (3) §Progressive loading's replacement note moves from future to past tense — PLT-082/083 shipped, with one carve-out: the מטה track is still a single full-pool load; (4) §Assign's `POST /hil/assign` basis is gone — assign is now `POST /api/candidates/{id}/assign`, reusing the same transaction. §Bulk actions verified against the shipped PLT-086 bar, which added one outcome the contract did not anticipate (`unassigned_ids`); one coverage gap is now recorded under Open questions. |
| 2026-07-19 | Initial contract authored from PLT-077 decisions + current `console.js` behaviour (PLT-079). PLT-089 will reconcile this document to as-built once adoption tasks land. |

## Open questions

**One open, recorded by the PLT-089 audit:**

- **The `failed` / `skipped` selection rule is unverified end-to-end.**
  §Bulk actions requires that after a bulk action ONLY `failed` rows stay
  selected. The shipped bar implements exactly that, and the `done` / `already`
  paths are covered by unit and e2e tests — but neither `failed` nor `skipped` is
  reachable through the UI with the current fixtures. `failed` is the endpoints'
  documented can't-happen safety bucket, and `skipped` would need an actor who
  can SELECT a candidate they cannot WRITE, which is impossible while every feed
  is already RBAC-scoped to the caller's branches. Closing it needs a fixture
  that grants visibility without write scope. Until then the rule holds by
  construction, not by test.

**Closed by the build:**

- The **hunt double-fire bug** (Epic 0 flag #2 — Enter in a hunt field fired both
  the panel keydown AND the form submit) is **fixed**: closed via console
  adoption (PLT-084) and held by `testenv/ui_specs/test_hunt_single_fire.py`.
- All PLT-077 decisions confirmed 2026-07-19 and unchanged since, except where
  Epic 5 superseded the keep-the-legacy-pages decision (see the inventory).
