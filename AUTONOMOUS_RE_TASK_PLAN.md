<!-- re-plan {"cycle_id":"RE-C613","revision":2,"status":"active","type":"offline PORT_ONLY RL_5 load-time wear-gate contradiction pinning","global_milestone":"G3","baseline_iteration":2779,"review_baseline":2780,"N":3,"latest_review":"reviews/review-RE-C613-r1.md","cycle_hard_max":10,"next_iteration":2781,"review_by_iteration":2783,"review_by_exclusive":true,"review_due_after_iteration":2782,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C613 r2/G3 - The dword-8 contradiction is pinned and bounded offline; the gate stays

[Review r1](reviews/review-RE-C613-r1.md) · [r1 plan](reviews/archive/RE-C613/task-plan-r1.md) · [r1 reports](reviews/archive/RE-C613/iteration-reports-r1.md) · [revision record](reviews/archive/RE-C613/revision-r1-to-r2.json)

**r1 was qualified at one start (2780).** The load path now relocates gated
clothing to the backpack in memory (worn order, wallet/worn delegate, file
untouched) and the admitted control is unchanged. Two of the three pinned
native re-saves match. At sheet dword 1 = 8 the port appends 381 while the
native re-save appended 297, and the ported rule's source (the
`ac_con_remeasure` frame set) says the opposite of that native save at the
same displayed constitution 12. The contradiction is real and open; the r1
acceptance - all three native re-saves - is not met.

## The contradiction

| observation | input | 297 | 381 |
| --- | --- | --- | --- |
| native re-save (direct group read) | dword 8, displayed con 12 | backpack | worn |
| native frame (visual paper doll) | sheet 8, displayed con 12 | worn | dropped |
| port `_gated_worn_mods` (words 297:7, 381:8, offset 5) | displayed con 12 | kept | dropped |

The three destination frames together fit 297 requiring 13 and 381 requiring
12 exactly (11: both drop; 12: only 297 drops; 13: none), i.e. the swapped
assignment. That is an attribution hypothesis from three points, not a
measured requirement, and no gate change follows from it.

## Outcome

One bounded offline item, no gate change, no save rewrite:

- **The contradiction is first-class in the test.** The focused hidden test
  asserts the three native observations against the load path by ordered
  groups (kind, reference, amount): dword 7 -> `[297, 381]` and dword 9 ->
  `[]`. At dword 8 it asserts BOTH values explicitly - the port's `[381]` and
  the native `[297]` - so the known disagreement is named and fails loudly if
  either side moves. No skip, xfail or loosened comparison.
- **The attribution is bounded from retained data only.** Compute what the
  port actually sees on the retained dword-8 save (level, worn set, displayed
  con) and compare it with the `ac_con_remeasure` con-12 point's recorded
  inputs; verify which retained frame artifacts exist and hash to the fixture.
  Record either a proved misattribution with its artifact, or the honest bound
  that the retained data cannot discriminate and the exact new native
  measurement that would decide.
- **The gate is unchanged.** `_gated_worn_mods`, the template words and the
  relocation behavior stay as measured; the port's own output is never
  re-pinned as native.
- **The r1 work stays green.** The relocation test and the saved view's gated
  test keep their assertions (control, ordered groups, sheet/totals/priority);
  only the dword-8 expectation becomes the pinned contradiction.

## Work

1. Read the three destination observations, the `ac_con_remeasure` threshold
   points and `worn_gating_rule`, `replay/hero_card.py:_gated_worn_mods` and
   the focused tests. Write the dword-8 expected-contradiction assertion first.
2. Compute from the retained dword-8 save the actual level, worn set and
   displayed con the port uses, and compare them with the recorded con-12
   point inputs. Record numbers, not assumptions.
3. Check the retained `ac_con_remeasure` frames and their hashes where present;
   an identification that is visual stays labelled visual.
4. Record in evidence which hypothesis the retained data supports, which it
   does not, and the exact measurement that would decide. Do not change the
   gate.
5. Keep the focused checks green.

## Verification and limits

Focused checks: `python tests/test_skirmish_viewer_path.py -k saved_gate`,
`python tests/test_save_corpus.py`, `python tests/test_hero_card.py`; run
`tests/test_effect_rows.py` only if the gate reader changes (it should not).

PORT_ONLY, value-level hidden Tk sampling; the three native re-saves are
untracked under `runs/`; the trigger time inside load is unknown; no new native
run; the `ac_con_remeasure` attribution is visual; the crafted copy is
artificial. G3 remains PARTIAL.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture, gate
bypass, legacy access or push. Protect immutable inputs and unrelated changes.
No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2779**; review baseline **2780** (the factual STATE
high-water). One start consumed (2780) of the hard maximum 10; nine remain.
N = **3** - a shorter interval for this concrete risk: the item ends once the
contradiction is pinned and the attribution bounded, and another start is not
useful without a new native measurement. First possible start **2781**; review
due when the third start above 2780 is consumed (2783) or earlier on
acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
