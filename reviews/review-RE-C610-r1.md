# Review RE-C610 r1/G3 - early interval review on acceptance

**Verdict: ACCEPT r1's primary outcome; QUALIFY two gaps in its wording and one
unproven edge. CLOSE RE-C610 COMPLETED at one start (2776) and open RE-C611.**

## What was actually delivered

- Iteration 2776 (commit `ac1913363a`,
  `evidence/rl5-worn-effect-detail-20261220.json`): the saved owner-item
  detail names a selected worn record's effective modifier rows (effect id,
  `_BONUS_FIELDS` short name or a numeric fallback, signed amount) from the
  same `_effective_rows` selection the stats use, and one summary label
  reports the worn set's totals from exactly one clocked
  `hero_card.effect_totals(saved_worn_mods, phase, hour, minute)` call.
- Both sizes (1280x720, 1440x1040) on a working copy under `runs/`: worn
  record 0's rows exact, record 5 (kind 9, reference 922) says `mods: none`,
  the summary equals an independent direct call and the ungated call, the
  container ordinal binding is independently decoded at every ordinal, and
  the working copy's sha256 is unchanged.
- Checks run by the iteration: `worn_effect_detail` 1 OK (6 s), `pair_swap`
  1 OK, `transfer_persists` 1 OK, `saved_owner` 4 OK, `test_effect_rows` 35
  OK, `test_hero_card` 16 OK. This review does not rerun them.

## Independently checked

- `replay/input_play.py:3420-3435`: exactly one `effect_totals` call, with the
  save clock, is made when the view opens; `:3725-3737` renders the summary
  label from that one precomputed dict; `:3610-3630` builds the detail rows
  from `_effective_rows([worn_mods[ordinal]], _template_rows)` and labels
  them with the same `effect_label` helper. The ordinal indexes the saved
  container order, not a filtered list.
- Fixture decode (`tests/fixtures/skirmish/rl5-viewer-slot1.sav`, my own
  offline read): 10 worn records. Record 0 is kind 11 reference 265 with
  saved rows `((7,2),(52,18))` - the saved branch. Record 9 is kind 15
  reference 76 whose effective rows `((11,2),(26,-30))` differ from its saved
  rows `((15,50),(44,25),(11,2),(26,-30))` - the template branch is exercised
  by the delivered code. Record 5 is empty. Worn-only totals cover 19 effect
  ids; `_gated_worn_mods` with the fixture's stats `(8,11,20,13,9,7,11)` and
  level 20 drops nothing, so `hero_card`'s totals equal the raw totals on
  this save.

## Qualified

- **"Mode" is not delivered and cannot be.** The r1 plan promised rows with
  "amount and mode". Saved extra records carry only `(effect, amount)`;
  `_template_rows` filters on the activation subtype and yields
  `(effect, amount)`; the port enters worn rows into the native combined
  aggregation as absolute (`flags 0x40`). There is no worn mode input to
  show, so the delivered signed amount is the honest content - but the plan
  text overstated it, and a future plan must not promise a worn mode.
- **The summary and detail use the raw worn set, not the loaded one.**
  `hero_card(world)` applies `_gated_worn_mods` before its totals; the view
  aggregates `saved_worn_mods` directly. On the admitted fixture nothing is
  dropped (above), so no disagreement is observable here, but on a save whose
  clothing record fails the load-time constitution gate the view would name
  rows and totals the loaded hero does not have. This is a real consumer
  edge, not merely a missing assertion.
- The view test asserts only record 0's detail and the empty record; the
  template branch is covered by `test_effect_rows`, not through the view.
- PORT_ONLY value-level hidden Tk; one admitted save fixture; the rows are
  read-only save data plus template inputs, not the played character's live
  effective state; no native reload comparison. G3 remains PARTIAL.

## Decision

The primary outcome - a worn record's modifiers and the worn set's totals
visible in the saved view, bound by container ordinal and checked against an
independent call - is achieved and honestly bounded at one start. The two
qualified gaps share one successor outcome (make the view report the sheet
the save would load), which is a new outcome rather than a test-only revision
of this one, so the cycle closes COMPLETED with the limits above, not native
parity.

**Next coherent outcome - RE-C611 r1/G3.** The saved owner-item view should
report the hero sheet the save would load: the load-time constitution gate
applied to the worn set (a gated record named as not worn at load and absent
from the totals), the container ordinals preserved for the existing transfer
and swap actions, and one sheet summary (maximum LIFE/ENERGY/AP/AC/capacity,
immunities and named bonuses) computed from ONE `hero_card(world)` read and
equal to an independent direct call at both sizes. Plan written with N=6,
baseline and review baseline 2776.
