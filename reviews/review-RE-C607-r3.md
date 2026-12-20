# Review RE-C607 r3/G4 - interval review on repeated equivalent failures

**Verdict: ACCEPT r3's two-record aging observation; QUALIFY the recorded
death boundary; EXTEND the same cycle to r4 (N=2, review baseline 2770) to
complete the explicit "a death is asserted" acceptance item.**

## What was actually delivered

Iteration 2769 (commit `ad3f9cb522`,
`evidence/rl5-two-record-aging-20261220.json`): round 4 survived, A repacked
live to `0x100` (provenance round 3), B was cast at round 4 and produced two
live records `[A 0x100, B 0x200]` with distinct provenance rounds (3, 4), and
`combined_effect_totals` equals the direct clocked `hero_card.effect_totals`
call at each stage. The 630 explanation of r1's no-op retreat is withdrawn as
unsupported; the cause stays UNKNOWN.

Iteration 2770 (commit `5aea16f858`,
`evidence/rl5-second-retreat-death-20261220.json`): the retreat search became
`_try_retreat`; after B, a second search (816 recorded attempts) executed a
registered walk to (55,74) and the following response killed the hero.

## Independently checked

- `runs/re-c602-2759/entry-chain-{1280x720,1440x1040}.json`: `round4` is alive
  with Training on, LIFE 15, one record `0x100` (source round 3); `second_cast`
  is admitted with `[0x100, 0x200]`; `round5` has `hero_alive false`,
  `training false`, `hero_life 0`, label `Training skirmish over: hero down
  (Ilon LIFE 99); pre-training state restored`, and the round is still 4.
- `tests/test_skirmish_viewer_path.py:9756-9772` really asserts the two-record
  state, the two distinct provenance rounds and the combined call.
- **The death boundary is NOT asserted for the observed death.** The death
  assertions (`:9784-9789`: held "hero down" label, Training off, snapshot
  gone, saved mirror restored) live in the `else` of "round 4 is alive and
  Training is on". Round 4 survived, so that branch never ran; `round5` is
  asserted only when the hero is alive (`:9773-9782`). The reports and STATE
  say the boundary "is asserted" - that is inaccurate. A regression that left
  Training on or the snapshot in place after the round-5 death would still
  pass.
- `_try_retreat` (`:9797-`) already sorts admitted cells by descending squared
  distance from Ilon's recorded position and clicks farthest-first. The
  executed retreat was therefore already distance-maximizing: the death is
  not explained by a naive retreat direction, and another survival attempt
  would repeat the same shape.

## Decision

The distinguishing case (the older record removed while the newer repacks) is
not observed: two executed, distance-aware retreats both ended in the death at
LIFE 15. The two-record state itself is observed and the totals are checked
against the direct call. The r3 plan's own bound would close the cycle at this
boundary, but one bounded r3 acceptance item remains open - the observed death
is recorded, not asserted. r4 completes it with N=2: record `saved_cast`,
`snapshot` and the last live round in the round-5 row, then assert the death
branch (held result, Training off, snapshot gone, mirror restored, LIFE 0,
round not advanced) or, if the hero survives, assert A removed while B
repacks.

## Limits and process

PORT_ONLY value-level hidden-Tk sampling; one admitted save fixture; no pixel
capture; the elapsed convention is the port's one minute per round; no seeding
of product state. 2770's start was recorded late (fifth in the session) and is
counted once. The 630 cause stays UNKNOWN.
