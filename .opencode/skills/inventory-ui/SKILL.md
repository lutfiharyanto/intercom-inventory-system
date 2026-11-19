---
name: Inventory Ledger UI
description: Use when editing the visual layer of the Flask inventory app (templates, static/css/style.css, docs/design/*). Encodes the Ledger direction, the token contract, the six mechanical gates, and the 5-criterion rubric so a change ships with evidence rather than opinion.
---

# Inventory Ledger UI

The app uses a direction called **Ledger**: warm paper, near-black ink, hairlines
instead of boxes, one accent (the ink itself). Read `docs/design/DESIGN.md`
before touching anything; it is the source of truth and this skill is the
operating procedure around it.

## Scope guard

Change only:

- `static/css/style.css`
- `templates/**/*.html`
- `static/fonts/*`
- `docs/design/*`

Do **not** change `app.py`, `db.py`, `schema.sql`, `static/js/app.js`, routes,
copy, or information architecture. Do not rename the product or its box mark.
Do not add dependencies, CDNs, or runtime font URLs.

If a task needs behaviour change, stop: that is out of scope and belongs in a
separate change with its own tests.

## Before editing

1. Read `docs/design/DESIGN.md` (tokens, component map, gates, rubric).
2. Look at `docs/design/after/` for the current state of the surface.
3. Reuse an existing class. Only add a rule when no class covers the role.

## Token contract

All colour, spacing, type, and geometry values live in `:root`. In a selector
use `var(--token)`. Never write a hex, `rgb()`, `hsl()`, px font size, or ad-hoc
radius outside `:root`.

Rounding is `0` or `2px`. No pill shapes. No decorative gradients or shadows.
The only permitted `box-shadow` is the `-webkit-autofill` inset.

Contrast: every text/background pair must be >= 4.5:1 (>= 3:1 for large text and
UI boundaries). Check before shipping; `--ink-faint` on `--paper` is the tightest
pair at 4.90:1, so do not lighten it.

## Behaviour hooks — must survive

`#sidebar`, `#sidebar-toggle`, `#sidebar-overlay`, `#confirm-dialog`,
`#confirm-form`, `#confirm-title`, `#confirm-message`, `data-delete-url`,
`data-delete-title`, `data-delete-message`, `data-dismiss-alert`,
`data-loading-text`, every form `name` and `csrf_token`, and the `num` class on
numeric cells (tested by `tests/test_categories.py`).

Every `.table-wrap` must keep `tabindex="0" role="region" aria-label="..."` so
wide tables stay keyboard-pannable on phones.

## The six gates

Run all of them, then report the numbers. A surface is not done until they pass.

| Gate | Check | Pass |
| --- | --- | --- |
| G1 tokens | grep `#[0-9a-fA-F]{3,8}` in `style.css` | every hit inside `:root` |
| G2 contrast | compute WCAG ratio per token pair | min >= 4.5:1 |
| G3 behaviour | `uv run pytest -q` | 39 passed, hooks intact |
| G4 external | grep `https?://` and `@import` | only SVG `xmlns` |
| G5 decoration | grep `gradient(` and `box-shadow` | only the autofill inset |
| G6 evidence | screenshots of every state at 1280/768/360 | no missing state |

Additional responsive gate: at 360/768/1280 the document must not scroll
horizontally (`documentElement.scrollWidth <= innerWidth`). Tables may scroll
inside `.table-wrap`; the page may not.

## The loop

One hypothesis per iteration. Budget: dashboard 4 iterations, every other
surface 2. Do not change tokens mid-surface; a token change restarts the drift
audit for every surface.

1. State the hypothesis as a measurable claim.
2. Make the smallest edit that tests it.
3. Run the gates.
4. Capture the affected states at all three widths.
5. Score the rubric. Keep, revert, or park.
6. Park after two iterations that gain less than 1 point.

## Rubric (1-5 each, pass >= 20/25, no criterion below 4)

1. **Domain fit** — hide the title; does it still read as an inventory system?
2. **Differentiation** — name two choices a default admin template would not
   make.
3. **Consistency** — every value resolves to a token; one primitive per role.
4. **Hierarchy** — one obvious first read per screen; at most two emphasis
   levels.
5. **Accessibility** — gates pass, focus visible, 360px usable, zoom 200% intact.

Record the score in `docs/design/loop-log.md` with the hypothesis and the
decision. Never report a surface as done without at least one remaining
weakness named.

## Forbidden patterns

These are the tells that made the original UI read as generated. Do not
reintroduce them:

- Navy + cyan palette, or any accent colour other than ink and the status inks.
- Gradient hairlines or gradient buttons.
- Pills, rounded badges with coloured dots.
- Uppercase tracked micro-labels outside table headers.
- A 1px border + 10px radius on every surface.
- Four equal-weight stat cards as the whole dashboard.
- Shadows used for elevation. Separation is done with rules.
- Icon soup in empty states.

## Voice

Sentence case. No exclamation marks. Table headers are the only uppercase text.
Numbers are tabular. Indonesian rupiah is formatted with dots (`Rp 26.530.000`).

## After the change

1. Update `docs/design/loop-log.md` (hypothesis, result, score, decision).
2. If a rule was added, reflect it in the component map in `DESIGN.md`.
3. Recapture `docs/design/after/` if any state's appearance changed.
4. Commit per surface with an English message, e.g.
   `fix(design): make wide tables keyboard-scrollable on mobile`.
