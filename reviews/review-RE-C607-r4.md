# Review RE-C607 r4/G4 - interval review on acceptance

**Verdict: ACCEPT r4's death-boundary assertion; QUALIFY the cycle outcome and
CLOSE RE-C607 PARTIAL (5 starts). Select a new coherent outcome for RE-C608
(G3 saved owner-item transfer).**

## What was actually delivered

Iteration 2771 (commit `0c716d7ab6`,
`evidence/rl5-death-boundary-asserted-20261220.json`): the round-5 row now
records the round, the last live round, `hero_alive`, hero LIFE, Training
state, the label, `saved_cast` and whether the Training snapshot exists, and
the test asserts BOTH branches. The retreat rows record the Ilon cell, hero
cells, squared distance, maximum admitted squared distance and skipped
clicked no-op cells; the second retreat is asserted accepted and settled. No
product code changed.

## Independently checked

- `tests/test_skirmish_viewer_path.py:9773-9803`: the round-5 row is asserted
  in both branches. If alive and Training on: round 5, one record `0x100`
  with source round 4. Otherwise: `hero_alive` false, Training false, LIFE 0,
  a `hero down` label, snapshot gone, `saved_cast == casts[0]['before']['mirror']`
  and `round <= last_live_round`. The r3 review's qualification - death
  recorded but not asserted - is genuinely closed; a regression in any of
  those fields now fails.
- The retreat check at `:9717-9722` asserts `accepted` and `settled`, and
  requires a recorded clicked no-op whenever the executed cell is not the
  maximum admitted distance.
- `runs/re-c602-2759/entry-chain-1280x720.json` and `-1440x1040.json`
  (current): `round5` = round 4, last live round 4, Training false,
  `hero_alive` false, LIFE 0, label `Training skirmish over: hero down
  (Ilon LIFE 99); pre-training state restored`, `saved_cast` `[80, 50, 38]`,
  snapshot false. `round4` is alive at round 4, the second cast was admitted
  with two records, the first retreat settled at (59,88) with
  `distance_sq 296 == max_admitted_sq 296`, and the second retreat was
  accepted and settled at (55,74).
- The two-record assertions and the `combined == direct clocked call` checks
  are unchanged at each stage.

The recorded death row keeps `round == last_live_round == 4`: the fatal
response does not advance the round.

## What remains (limits)

- **The older record's removal while the newer repacks stays unobserved.**
  At round 4 the hero has LIFE 15 and one Ilon hit ends the response, so the
  round-5 tick that would age A to elapsed 2 while B ages to 1 never runs.
  Both executed retreats were already distance-maximizing, so a further
  survival start would repeat the same shape; r4 spent no second start on
  it, correctly.
- PORT_ONLY value-level hidden-Tk sampling; one admitted save fixture; no
  pixel capture; the elapsed convention is the port's one minute per round;
  the demo record is not a save record.
- The r1 no-op retreat cause stays UNKNOWN; the 630 explanation remains
  withdrawn as unsupported.

## Decision

The r4 acceptance item is complete and honestly limited: the death is now
asserted, and the only unobserved aging case is bounded by hero survival, not
by missing work in the plan. The cycle has consumed 5 of the hard maximum 10
starts; spending the remaining interval start on the same shape would be a
repeated equivalent attempt. **Close RE-C607 as PARTIAL** (the r1 plan's
"one tick later the earlier record is removed while the later is repacked"
is still unobserved) and choose a new task on the playable spine.

**Next coherent outcome - RE-C608 r1/G3.** The saved owner-item view
(`open_saved_owner_items` in `replay/input_play.py`) is the port's only RL_5
inventory surface and it is strictly read-only: a player can inspect the
saved worn and backpack records but cannot move one. `replay/save_editor.py`
already carries the measured write path (`NativeSave.move_item`, `rebuild`,
`install`; the slot1 group transfer was matched against native reloads), and
the view already holds the exact owner records and slot identity it would
need. Nothing joins them, and no consumer proves that a moved record
persists. RE-C608 takes one bounded transfer on a working copy, rereads the
rebuilt save, and refuses (bytes unchanged) when the measured rules or the
admission do not allow it.

No reporter is dispatched from this review; the genuine close is reported
after default activates the successor.
