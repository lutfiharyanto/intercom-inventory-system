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

## Parked

**Mobile wide tables** (items list, categories list, dashboard panel).

- Symptom: at 360px the table clips mid-column inside `.table-wrap`.
- Why it is not fixed here: correct solutions are structural (card list on
  mobile) or a markup change (`tabindex="0"`, `role="region"`, visible scroll
  affordance). Both are outside "visual layer only".
- Options for the next decision:
  1. Add `tabindex="0"` and `aria-label` to `.table-wrap` and a 3px right rule
     as a scroll hint. Small, honest, keyboard-accessible, still scrolls.
  2. Build a mobile card layout for rows below 640px. Better, but it is a
     structural change and needs its own iteration budget.
- Until decided, the score stays at 3 for those surfaces; the redesign is
  therefore not at exit criteria.

## Next surfaces if the loop continues

1. Decide the parked mobile table item.
2. Re-run G1-G6 after the decision.
3. Add the skill file (`.opencode/skills/inventory-ui/SKILL.md`) encoding this
   loop, the gate commands, and the rubric.
