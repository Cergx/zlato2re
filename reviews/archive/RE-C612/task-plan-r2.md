<!-- re-plan {"cycle_id":"RE-C612","revision":2,"status":"active","type":"offline PORT_ONLY RL_5 gated saved sheet acceptance","global_milestone":"G3","baseline_iteration":2777,"review_baseline":2778,"N":3,"latest_review":"reviews/review-RE-C612-r1.md","cycle_hard_max":10,"next_iteration":2779,"review_by_iteration":2781,"review_by_exclusive":false,"review_due_after_iteration":2781,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C612 r2/G3 - The gated-exclusion acceptance is completed on the crafted copy

[Review r1](reviews/review-RE-C612-r1.md) · [r1 plan](reviews/archive/RE-C612/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C612/iteration-reports-r1.md) · [revision record](reviews/archive/RE-C612/revision-r1-to-r2.json)

**r1 was accepted on its primary outcome at one start (2778).** The crafted
low-constitution working copy makes a clothing record fail the load-time gate;
the withdrawn viewer at both sizes shows the marked detail, the named
exclusion count and gated worn totals that differ from the raw aggregation;
the crafted sha256 is unchanged and the priority input now aggregates the
gated set with the save clock. The review qualified four reachable edges:
the modified-world summary check covers only LIFE, AC and one-directional
worn bonuses although AP (38->30) and capacity (48->42) also change; the worn
totals are never compared with the card's `effect_totals`; `skirmish_priorities`
(the turn-order consumer) is unasserted although the hero priority really
changes 63 -> 62; and a silent fallback in `read_save_state` can restore the
raw clockless totals.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, on the same crafted working copy under `runs/`:

- **The modified-world sheet is exact.** The `loaded hero sheet` summary
  equals an independent `hero_card(crafted_world)` call for every derived
  field it shows - maximum LIFE/ENERGY/AP, AC, capacity, immunities and named
  bonuses - in BOTH directions: every card value is present and no stale raw
  value remains. The observed modified values (LIFE 67, AP 30, capacity 42,
  AC 12) are recorded.
- **The totals are the card's.** The `worn effect totals` line equals
  `hero_card(crafted_world)['effect_totals']` and differs from the raw
  aggregation over the un-gated worn set.
- **The priority consumer agrees.** `skirmish_priorities(read_save_state(
  crafted))['hero']` equals an independent `native_priority` computation over
  the root block attributes plus the card's totals input (id-24 modifier and
  the dword-35 doubling rule). The observed values are recorded: 63 on the
  admitted save, 62 on the crafted copy.
- **The admitted control is pinned in the same pass.** On the unmodified
  admitted save: nothing dropped, the totals equal the raw aggregation and the
  card, and the hero priority is 63.
- **No silent fallback.** The priority input is computed once from the gated
  set with the save clock; a failure of that aggregation is explicit, never a
  quiet substitution of the raw or clockless totals.

## Work

1. Read the crafted test and `replay/input_play.py:read_save_state`. Write the
   failing assertion first where a behavior differs.
2. Extend `test_saved_gate_exclusion_in_the_owner_view` with the exact
   modified-world summary, the card totals, the priority consumer and the
   admitted control; keep the crafted-value search, the double rebuild, the
   unchanged sha and the clean close.
3. Remove the silent fallback around the gated priority aggregation. If a
   deterministic trigger for a failure exists, prove it RED first; otherwise
   record that the error path is unreachable by construction.
4. If the card and the summary or priority disagree, fix the cause and keep
   the focused checks green. Keep the recorded boundaries.

## Verification and limits

Focused checks: `python tests/test_skirmish_viewer_path.py -k saved_gate`,
`-k saved_sheet`, `-k worn_effect_detail`, `-k pair_swap`,
`-k transfer_persists`; `tests/test_hero_card.py`, `tests/test_effect_rows.py`
and `tests/test_combat_sim.py` (priority arithmetic) if those modules change.

PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture plus one
crafted copy derived from it; the crafted copy is an artificial sheet, not an
admitted game state; the sheet is the port's derived formulas, not a native
observation; no native reload comparison; no pixel capture. G3 remains
PARTIAL.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. Protect immutable inputs and unrelated changes.
No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2777**; review baseline **2778** (the factual STATE
high-water). One start consumed (2778) of the hard maximum 10; nine remain.
N = **3** (a bounded acceptance pass with a concrete risk, not a quota): the
exact modified-world summary, the card totals, the priority consumer, the
admitted control and the fallback removal. First possible start **2779**;
review due after the third start (2781) or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
