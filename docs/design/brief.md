# Design brief — Ledger

Visual redesign of the inventory app. Scope is **presentation only**: tokens,
typography, and component styling. Routes, information architecture, behaviour,
`app.py`, `db.py`, and `static/js/app.js` stay untouched.

## Product

An inventory system for tracking product codes, categories, prices, stock, and
minimum stock levels. Signed in as a single admin. Used in short, frequent
sessions: check what needs restocking, add an item, fix a count.

## Who uses it

- A lab or warehouse administrator working at a desk, and occasionally on a
  phone while standing next to the shelf.
- They care about: which items are low, what the code is, how many are left,
  what it costs. Not about charts, not about a dashboard "experience".

## Feeling

Like a well-kept stock ledger: precise, quiet, legible at a glance, trustworthy.
Paper and ink, not glass and neon. The data is the ornament.

## Art direction: Ledger

| Decision | Choice |
| --- | --- |
| Surface | Warm paper (`#f4f1e9`), raised sheets slightly lighter |
| Ink | Near-black (`#1c1a17`), muted (`#5b554b`), faint (`#8a8272`) |
| Rules | Hairlines do the separating; no card borders around everything |
| Accent | Ink itself for primary actions. Status colours are muted inks |
| Signature | A single ledger margin rule on the left of the content column |
| Numerals | Tabular, right-aligned, mono for codes and quantities |
| Status | Square 1px tags, no pills, no dots |
| Radii | 0 and 2px only |
| Elevation | None. Separation is lines, not shadows |

### Anti-references

1. Dark navy + cyan SaaS dashboard (the current theme).
2. Gradient-purple "AI" landing page.
3. Glassmorphism / frosted panels.
4. Rounded pill badges with status dots.

## Palette

Twelve colour tokens plus one scrim. No colour literal may appear outside `:root`.

| Token | Value | Role |
| --- | --- | --- |
| `--paper` | `#f4f1e9` | page background |
| `--paper-raised` | `#fbf9f4` | panels, form inputs |
| `--ink` | `#1c1a17` | primary text, primary button fill |
| `--ink-muted` | `#5b554b` | secondary text |
| `--ink-faint` | `#8a8272` | column labels, hints |
| `--rule` | `#ddd6c7` | table hairlines |
| `--rule-strong` | `#bdb4a1` | header and table-end rules |
| `--margin-rule` | `#c98b7a` | ledger margin rule |
| `--ok` | `#2f5d43` | in stock |
| `--low` | `#8a5f16` | low stock |
| `--out` | `#8c3a2b` | out of stock, destructive |
| `--focus` | `#1f4e3d` | focus ring |
| `--scrim` | `rgba(28, 26, 23, 0.38)` | modal backdrop, overlay |

Contrast is verified per pair at Bootstrap; anything below 4.5:1 for normal text
is rejected (WCAG AA). `--low` is deliberately darker than a "nice" ochre for
this reason.

## Typography

Self-hosted variable WOFF2, no CDN.

| Role | Family | Notes |
| --- | --- | --- |
| Display | Newsreader | page titles, wordmark, hero figure |
| UI | Public Sans | labels, table body, forms, buttons |
| Data | IBM Plex Mono | item codes, numeric columns |

Scale: `12 / 13 / 14 / 16 / 20 / 26 / 34 / 44`. Body 16px.
Only table headers may be uppercase with tracking (11px, `0.06em`).

## Component rules

- **Buttons** — 36px tall, 2px radius. Primary = ink fill. Secondary = 1px
  rule. Ghost = text with underline on hover. No shadows, no gradients.
- **Table** — double rule under the header, hairlines between rows, strong rule
  after the last row. Numeric cells right-aligned and tabular.
- **Status tag** — 1px border, square, text only, colour from the status ink.
- **Forms** — labels above, 1px inputs on raised paper, focus ring at 2px
  offset, errors in `--out` with the border colour changed.
- **Sidebar** — a spine, not a card: hairline on the right, active item marked
  by a 2px ink rule and ink text, no filled background.
- **Empty state** — headline plus one line plus optional action, no icon soup.
- **Dialog** — paper sheet, 1px strong rule, ink backdrop at low opacity.

## Forbidden patterns

These are the tells that make the current UI read as generated:

| Pattern | Where it is now |
| --- | --- |
| Navy + cyan palette | `static/css/style.css:3-31` |
| Gradient hairline on stat cards | `style.css:629-638` |
| Dot inside every badge | `style.css:790-796` |
| Uppercase tracked micro-labels everywhere | `style.css:640-647`, `:724-735` |
| Primary-coloured numbers | `style.css:649-657` |
| Uniform 1px border + 10px radius on every surface | `style.css:620-682` |
| Four equal-weight stat cards as the whole dashboard | `templates/dashboard.html:6-27` |
| System font stack with no display voice | `style.css:29` |

## Accessibility targets

- Contrast >= 4.5:1 normal text, >= 3:1 large text and UI boundaries.
- Focus visible on every interactive element, 2px ring with offset.
- No horizontal document scroll at 360px (the item table scrolls inside its own
  wrapper, which is existing behaviour).
- `prefers-reduced-motion` respected; no animation required to understand state.
- Native `<dialog>` keeps focus trapping; `aria-*` attributes preserved.

## Loop

Per surface, maximum iterations: dashboard 4, everything else 2 (14 total).

1. One measurable hypothesis.
2. Edit, without changing tokens.
3. Mechanical gates G1-G6 (tokens, contrast, pytest + hooks, no external
   assets, no decorative gradients/shadows, screenshot evidence).
4. Screenshots at 1280 / 768 / 360 plus the ugly states.
5. Rubric score, 5 criteria x 1-5.
6. Keep, revert, or park. Park after two iterations with a gain below 1.

Pass threshold: total >= 20/25 with no criterion below 4.
Token changes restart the drift audit for every surface.

## Decisions log

| Date | Decision | By |
| --- | --- | --- |
| 2026-11-19 | Direction A (ledger), visual layer only, self-hosted fonts | user |
| 2026-11-19 | Repo private: `intercom-inventory-system` | user |
| 2026-11-19 | Brand name and box mark unchanged | user |
| 2026-11-19 | Budget: dashboard 4 iterations, other surfaces 2 | user |

## Baseline: observed problems

Captured in `docs/design/before/` (10 states x 3 widths).

- At 360px the item table is clipped after the category column; price, stock,
  status, and row actions are only reachable by horizontal scroll. Existing
  behaviour, documented so the redesign does not "fix" it by accident, and
  revisited only if it can be solved with CSS alone.
- Flash alerts auto-dismiss after 5s and fade with `opacity`; the new alert
  styling must stay legible while fading.
- `select` uses a hard-coded SVG chevron colour (`style.css:285`) that assumes a
  dark background.
- `html { color-scheme: dark }` (`style.css:39-41`) must become `light`, or
  native scrollbars and controls stay dark.
- Autofilled inputs need an explicit `-webkit-autofill` override on paper.
