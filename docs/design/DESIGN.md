# Ledger design system

Single source of truth for the inventory UI. Read this before changing any
markup or CSS. The visual direction is **Ledger**: paper and ink, rules instead
of boxes, one accent — the ink itself.

- Brief and rationale: `docs/design/brief.md`
- Baseline and current screenshots: `docs/design/before/`, `docs/design/after/`
- Component specimen: `docs/design/styleguide.html`

## Non-negotiables

1. **Visual layer only.** `app.py`, `db.py`, `schema.sql`, and `static/js/app.js`
   are untouched. Do not change routes, information architecture, or copy.
2. **No new dependencies, no CDN.** Fonts are self-hosted in `static/fonts/`.
3. **No colour literal outside `:root`.** No `#hex`, `rgb()`, or `hsl()` in a
   selector. Derive everything from tokens.
4. **Preserve behaviour hooks.** `#sidebar`, `#sidebar-toggle`,
   `#sidebar-overlay`, `#confirm-dialog`, `#confirm-form`, `#confirm-title`,
   `#confirm-message`, `data-delete-url`, `data-delete-title`,
   `data-delete-message`, `data-dismiss-alert`, `data-loading-text`, form
   `name`/`csrf_token` attributes, and the `num` class on numeric cells.
5. **Radii are 0 or 2px only.** No pill shapes.
6. **No decorative gradients or shadows.** The only allowed `box-shadow` is the
   `-webkit-autofill` inset in `style.css`, which is functional.

## Tokens

All in `:root` at the top of `static/css/style.css`.

| Token | Value | Use |
| --- | --- | --- |
| `--paper` | `#f4f1e9` | page |
| `--paper-raised` | `#fbf9f4` | sheets, inputs, row hover |
| `--ink` | `#1c1a17` | text, primary button |
| `--ink-muted` | `#4a443a` | secondary text |
| `--ink-faint` | `#6f6858` | labels, hints, input borders |
| `--rule` | `#ddd6c7` | hairlines |
| `--rule-strong` | `#bdb4a1` | header and section rules |
| `--margin-rule` | `#c98b7a` | ledger margin line (decorative) |
| `--ok` | `#2f5d43` | in stock |
| `--low` | `#8a5f16` | low stock |
| `--out` | `#8c3a2b` | out of stock, destructive |
| `--focus` | `#1f4e3d` | focus ring |
| `--scrim` | `rgba(28, 26, 23, 0.45)` | modal backdrop, mobile overlay |

Measurements: `--fs-*` 12/13/14/16/20/26/34/44, `--sp-1..7` 4/8/12/16/24/32/48,
`--r-0` 0, `--r-1` 2px, `--sidebar-w` 236px, `--content-max` 1180px.

Contrast ratios (measured, paper / paper-raised): ink 15.38 / 16.50,
ink-muted 8.54 / 9.16, ink-faint 4.90 / 5.26, ok 6.72 / 7.21,
low 4.99 / 5.35, out 6.75 / 7.24, focus 8.40. All pass WCAG AA for normal text.

## Typography

- Display: **Newsreader** (variable) — page titles, card headings, hero figures.
- UI: **Public Sans** (variable) — labels, tables, forms, buttons.
- Data: **IBM Plex Mono** — item codes and monospace identifiers.

Only `th` may be uppercase with tracking (11px, `0.06em`). Everything else is
sentence case. Numbers use `font-variant-numeric: tabular-nums lining-nums`.

## Component map

| Element | Class | Shape |
| --- | --- | --- |
| Page shell | `.sidebar`, `.topbar`, `.content` | Spine + page, separated by rules, no shadows |
| Ledger margin | `.content::before` | 1px `--margin-rule` at 16px, hidden below 640px |
| Figures | `.stats-grid` + `.stat-card` | One strip divided by vertical rules |
| Section | `.card` | No box: top rule + ruled header |
| Data table | `.table` | Double rule under header, hairlines, strong rule after last row |
| Status | `.badge-in/low/out` | Square 1px tag, no fill, no dot |
| Form sheet | `.card.form-card` | Raised paper, ink rule on top |
| Feedback | `.alert-*` | Left rule carries the status colour; text stays ink |
| Actions | `.btn-primary` | Ink fill, paper text |
| Dialog | `.modal` | Raised paper, 2px ink top rule, scrim backdrop |

## Gates

Run before claiming any surface is done. All are mechanical.

| Gate | Command / check | Pass when |
| --- | --- | --- |
| G1 tokens | `Select-String static/css/style.css -Pattern '#[0-9a-fA-F]{3,8}'` | every hit is inside `:root` |
| G2 contrast | token ratio probe (see `docs/design/loop-log.md`) | >= 4.5 normal, >= 3 large |
| G3 behaviour | `uv run pytest -q` + hook grep | 39 passed, all hooks present |
| G4 external assets | grep `https?://` and `@import` | only SVG `xmlns` |
| G5 decoration | grep `gradient(` and `box-shadow` | only the autofill inset |
| G6 evidence | screenshots 1280/768/360 for every state | no missing state |

## Rubric

Score 1-5 each. Pass at >= 20/25 with no criterion below 4.

1. **Domain fit** — remove the title; does it still read as an inventory system?
2. **Differentiation** — name two visual decisions a default admin template
   would not produce.
3. **Consistency** — zero ad-hoc values; same primitive for the same role.
4. **Hierarchy** — one obvious first read per screen; at most two emphasis
   levels.
5. **Accessibility** — gates pass, focus visible, 360px usable, zoom 200% intact.

## Adding a page

Use existing classes. If a new variant is genuinely needed, add a token and a
primitive rule to `style.css` first, then use it — never inline values. After
the change, repeat gates G1-G6 and add the surface to the loop log.

## Known parked issue

At 360px the item table (7 columns), the category table, and the dashboard
"needs attention" table overflow their wrapper. This is pre-existing behaviour:
the tables scroll horizontally inside `.table-wrap`, but the wrapper is not
keyboard-focusable and there is no visual scroll affordance. Fixing it properly
requires either a mobile card layout (structural change, outside the visual
scope) or adding `tabindex="0"` and a scroll hint to the wrapper (markup
change). Parked pending a decision; it is not silently "fixed".
