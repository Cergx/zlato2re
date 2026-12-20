# Review RE-C612 r2/G3 - early interval review on acceptance

**Verdict: ACCEPT r2. CLOSE RE-C612 as COMPLETED (2 starts: 2778, 2779) and
select RE-C613 with the load-time wear-gate relocation outcome.**

## What was actually delivered

- Iteration 2779 (commit `7858e626b5`,
  `evidence/rl5-gated-acceptance-complete-20261220.json`) closes the four edges
  the r1 review qualified: the modified-world sheet summary is asserted exact in
  both directions against an independent `hero_card(crafted_world)` (every
  derived value present, every differing stale raw value absent), the worn-totals
  line equals the card's `effect_totals`, `skirmish_priorities` is asserted
  against an independent `native_priority` computation over the root block plus
  the card totals, the admitted save is pinned as a control in the same pass,
  and the silent raw fallback in `read_save_state` is removed.

## Independently checked

- Own offline computation (no Tk, no game) on `rl5-viewer-slot1.sav` and a
  crafted copy at sheet dword 1 = 8 (drops clothing 381, two identical
  rebuilds): the view summary's maximum LIFE/AP/capacity/AC are 67/30/42/12,
  equal to `hero_card(crafted_world)`; `effect_totals(gated)` equals the card's
  `effect_totals` and differs from the raw aggregation; the
  `skirmish_priorities` hero value is **62** and equals an independently
  recomputed `native_priority`; on the admitted save nothing is dropped, the
  totals equal both the raw aggregation and the card, the priority is **63**,
  and the fixture sha256 is unchanged.
- `tests/test_skirmish_viewer_path.py:9738-9960`: the assertions are real - the
  both-direction summary loop covers LIFE/ENERGY/AP/AC/capacity plus stale raw
  values, the totals line is compared with the card, and the priority consumer
  plus the admitted control (63) are asserted, not echoed.
- `replay/input_play.py:913-948`: the priority input is computed once from the
  gated set with the save clock; a failure leaves it explicitly `None` (and
  `skirmish_priorities` then omits the hero) instead of substituting raw or
  clockless totals. The remaining clock default is a clock fallback, not a
  totals fallback.

## Limits that remain

PORT_ONLY value-level hidden Tk; the crafted copy is an artificial sheet, not an
admitted game state; one admitted save fixture; no native reload comparison; the
failure path is unreachable by construction (recorded). G3 remains PARTIAL.

## Next coherent outcome

The gate's native consequence at load is still missing in the port: the native
returns failing clothing to the backpack, and three native re-saves are already
pinned (`tests/fixtures/slot1_equipment_destination.json`, retained as
`runs/regen-watch/5516-slot15/16/17.sav`): constitution 11 -> 297 and 381
appended in worn order (worn 8, backpack 126), 12 -> only 297 (9/125), 13 ->
nothing (10/124). The port's reader parses those three saves exactly, so the
successor has a native-backed acceptance. The current view only marks the
records and keeps them worn.

## Decision

The r2 outcome is achieved with honest limits and no new evidence could change
that verdict. RE-C612 closes COMPLETED at two starts; the successor is RE-C613
r1/G3, N=6, review baseline 2779.
