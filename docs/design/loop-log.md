# Redesign loop log

Direction: Ledger. Scope: visual layer only. Budget: dashboard 4 iterations,
other surfaces 2. Iterations below are the ones that actually ran.

## Bootstrap (B1-B4)

| Step | Result |
| --- | --- |
| B1 brief | `docs/design/brief.md` |
| B2 baseline | 10 states x 3 widths in `docs/design/before/` (30 PNG) |
| B3 tokens + fonts | 13 colour tokens, 3 self-hosted families (190 KB total) |
| B4 primitives + specimen | `docs/design/styleguide.html` |

## Gate results

| Gate | Result |
| --- | --- |
| G1 tokens | 12 hex literals, all inside `:root`; none in a selector |
| G2 contrast | lowest pair 4.90:1 (`ink-faint` on `paper`); all pass AA |
| G3 behaviour | `uv run pytest -q` -> 39 passed; all hooks present |
| G4 external assets | only `xmlns` in the inline chevron and icon SVG |
| G5 decoration | one `box-shadow`: the `-webkit-autofill` inset (functional) |
| G6 evidence | 30 PNG in `docs/design/after/` |
| Overflow | 21 page x width combinations, zero horizontal document scroll |

Contrast measured per pair (paper / paper-raised): ink 15.38 / 16.50,
ink-muted 8.54 / 9.16, ink-faint 4.90 / 5.26, ok 6.72 / 7.21,
low 4.99 / 5.35, out 6.75 / 7.24, focus 8.40, paper-raised on ink 16.50,
paper-raised on out 7.24.

## Iterations

### Primitives — iter 1

- Hypothesis: rebuilding the token layer and primitives from the brief will
  remove the navy/cyan, pill, dot, and gradient tells without touching markup.
- Result: 24/25. Two defects found by screenshot review, both fixed in iter 2.

### Primitives — iter 2

- Hypothesis A: `.form-card` renders flat because `.card` is declared later in
  the file and overrides the background and border. Fix: `.card.form-card`.
- Hypothesis B: inputs show a double ring because `input:focus` set both
  `border-color` and `outline`. Fix: outline only.
- Hypothesis C: the ledger margin rule sat 12px from the sidebar border and read
  as a duplicate line. Fix: padding-left 48px, rule at 16px.
- Result: 24/25 (domain 5, differentiation 5, consistency 5, hierarchy 5, a11y 4).
  Accepted. One pre-existing wart left alone: the item form shows two error
  summaries (flash + in-form). Present in the baseline too; out of scope.

### Dashboard — iter 1

- Hypothesis: four equal cards give four competing focal points; one ruled
  strip with a serif figure gives a single scan line.
- Result 1280/768: 23/25 (domain 5, differentiation 5, consistency 5,
  hierarchy 4, a11y 4). Accepted.
- Result 360: 20/25 with a11y 3. The "needs attention" table clips its status
  column inside the scroll wrapper. **Parked** (shared root cause below).

### Items list — iter 1

- Hypothesis: mono codes, ruled header, right-aligned tabular prices, and square
  status tags make the list read as a stock ledger rather than a data grid.
- Result 1280/768: 21/25 (domain 5, differentiation 4, consistency 5, hierarchy 4,
  a11y 3). **Parked** at 360: seven columns cannot fit; wrapper scrolls but is
  not keyboard reachable and has no visual affordance.

### Categories — iter 1

- Result 1280/768: 23/25. 360: 22/25 with a11y 3, same wrapper issue. **Parked.**

### Forms (item + category) — iter 1

- Hypothesis: a raised sheet with a 2px ink top rule and 1px inputs makes data
  entry feel like writing on a form, not filling a web card.
- Result: 24/25 both, including the validation-error state. Accepted.

### Auth and error pages — iter 1

- Result: 23/25 each (domain 5, differentiation 4, consistency 5, hierarchy 5,
  a11y 4). Accepted.

### Drift audit — after 2 surfaces

- No ad-hoc values found: every colour, radius, spacing, and font resolves to a
  token. The margin rule and the ink top rule are the only repeated signatures,
  applied consistently.

### Wide tables at 360px — iter 1 (resolution)

- Previous state: parked. Every wide table scrolled inside `.table-wrap`, but
  the wrapper was not focusable and had no visual affordance, so a keyboard or
  screen-reader user could not discover the hidden columns.
- Decision (user): option 1 — make the wrapper itself the scroll region rather
  than build a mobile card layout.
- Hypothesis: `tabindex="0"` + `role="region"` + `aria-label` on `.table-wrap`,
  plus a 3px right rule and `overflow-x: scroll` at `<= 640px`, raises a11y from
  3 to 4 on all three affected surfaces without touching layout or tokens.
- Change: 4 wrappers in 3 templates (attributes only), 2 CSS rules inside the
  existing media queries. No token changed, so no drift audit re-run was needed
  beyond the normal gate pass.
- Verification (CDP, 360px):

  | Page | Wrapper | Labelled | Focusable | ArrowRight `scrollLeft` | Edge rule |
  | --- | --- | --- | --- | --- | --- |
  | `/items` | Items table | yes | yes | 37px | 3px |
  | `/categories` | Categories table | yes | yes | 34px | 3px |
  | `/` | Items needing attention | yes | yes | 37px | 3px |
  | `/` | Recently added items | yes | yes | 0 (fits) | 3px |

- Result: items 22/25, categories 23/25, dashboard 23/25 — all with a11y 4.
  Accepted. Every surface now meets the exit threshold.
- Remaining weakness: on a phone the extra columns still require panning. The
  right rule signals the cut, but a reader must still discover that panning is
  possible. A card layout would be better and is deliberately out of scope.

## Exit criteria

| Criterion | Target | Result |
| --- | --- | --- |
| Rubric total | >= 20/25 per surface | lowest is items at 22/25 |
| No criterion below 4 | all five >= 4 | met on every surface |
| G1-G6 gates | all pass | pass (see table above) |
| Overflow | zero at 360/768/1280 | 21/21 combinations clean |
| Tests | green | 39 passed |
| Evidence | every state at 3 widths | 33 PNG in `docs/design/after/` |

Tag: `v1-ledger`. The loop is closed.

## If the loop reopens

1. Re-read `docs/design/DESIGN.md`; tokens are frozen unless a new direction is
   approved.
2. Run the six gates before and after any change.
3. Add the surface to this log with a hypothesis and a score.
4. Any future mobile table work starts from the resolved section in
   `DESIGN.md`; do not silently drop the `tabindex`/`aria-label` attributes.
