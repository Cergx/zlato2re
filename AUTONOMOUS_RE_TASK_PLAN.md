<!-- re-plan {"cycle_id":"RE-C626","revision":1,"status":"active","type":"investigation+conditional fix: separate town-sheet from combat-sheet capacity on the same crafted saves (pre-registered rival predictions, at most two discriminating native sheet reads after the C625 static/context binding and runtime AP identity), fix the sheet surface only on a rule reproducing every retained point per context","global_milestone":"G3","baseline_iteration":2842,"review_baseline":2842,"N":6,"latest_review":"reviews/review-RE-C625-r1.md","cycle_hard_max":10,"next_iteration":2843,"review_by_iteration":2849,"review_by_exclusive":true,"review_due_after_iteration":2848,"planned_game_sessions":2,"game_sessions_max":4} -->
# RE-C626 r1/G3 - Separate the sheet capacity context on the same saves, then fix the sheet surface only on a bound rule

[Review C625 r1](reviews/review-RE-C625-r1.md) · [C625 closure](reviews/archive/RE-C625/closure.json) · [C625 r1 final plan](reviews/archive/RE-C625/task-plan-r1.md) · [C625 r1 reports](reviews/archive/RE-C625/iteration-reports.md) · [Capacity/AP static evidence](evidence/rl5-c625-capacity-ap-static-20261221.json) · [Fast-flag evidence](evidence/rl5-c625-fast-flag-no-flip-20261221.json) · [Runtime AP-debit evidence](evidence/rl5-c625-runtime-ap-debit-20261221.json)

**Predecessor closed honestly.** RE-C625 closed PARTIAL at
five starts (2838-2842; the sixth planned start surrendered):
the capacity x1.1 input is bound statically to a
sheet-object flags bit (2838: +0xf8 bit 0x2000 AND
settings[0x1407fc64]+0x8c == 0; x1.5 = sheet skill6 >= 5;
`FUN_1400c458` term suppressed by its second argument), and
native sampling showed that input is combat-context sheet
state, not an actor save field - the sampled actor's bit
never flips across two sessions (728 + 942 samples) while
the AP current recomputes 38 -> 32 exactly at combat entry
(2840-2841). The port's out-of-combat surfaces match the
no-flag rule exactly (Vertas 20.1, slot2 41.4) and
`combat_sim` does not consume `action_points`, so no port
formula change landed. actor+0x1504 is proven the spendable
AP pool by measured movement debits and a turn reset (2842),
and the saved hero summary now carries `action_points` to
the owner view (2839). What was never taken is the
sheet-display separation itself: the crafted level-20
sheets show x1.1 (44.0/46.2/48.4, AP current 32/34/38)
while town reads show no-flag, so level and display context
remain confounded *for the sheet*, and the port pool on the
crafted saves in the combat context is still the no-flag
28/30/34 against native current 32/34/38. The sheet-object
flag itself was never located. The level-4 pair (port
27/38 vs native 20/32, never mixed) stays the C619/C623
worn-effect boundary, usable here only as a capacity point
at native effective inputs.

## Outcome

One sheet capacity/AP rule per context is either bound
against every retained point and fixed at the implicated
sheet surface (crafted town values pinned; consumer
acceptance green), or the town sheet is shown to already
match the port's no-flag rule and the combat-context branch
ends as a named boundary with rival predictions published
against observations and no port change. Review on
acceptance or boundary after the bounded steps below; in
any case after the sixth start (2848). Unused starts
surrendered.

- **Pre-register rival predictions (no load).** Update the
  rival table with 2838-2842: context (town no-flag /
  combat x1.1), level, skill6, settings gate. For each
  staged save/context pair, write predicted capacity AND AP
  max/current before any load; surviving rivals must differ
  by >=2 AP or >=1.0 capacity on the staged read. Retained
  points: town no-flag (Vertas 20.1, slot2 41.4), combat
  x1.1 (slot1 52.8, slot3 36.08; dword7 turn-start pool
  32/36 from 2842), crafted level-20 sheet x1.1
  (44.0/46.2/48.4, AP 32/36, 34/36, 38/38), level-4 no-flag
  at native effective inputs.
- **The discriminating sheet reads (at most two native
  starts).** On crafted-dword7, read the sheet as displayed
  in town (capacity, AP max, AP current) - the read C625
  never took - against the combat-context value already
  bound (`actor+0x1504` turn-start 32, sheet max 36), or a
  combat sheet read if reachable in the same staged
  session. Stage only in the disposable work runtime;
  record displayed vs port-computed per context at native
  effective inputs. A second staged save (dword8, or the
  level-4 control at native effective inputs) is spent
  only if exactly two rivals survive the first read and
  disagree on its prediction - never a third native sheet
  experiment.
- **Conditional fix only on a bound rule.** Bound = one
  rule, with its input available in the port at the surface
  it governs, reproduces capacity, AP max and AP current at
  every retained point per context (level-4 at its native
  tuple; its worn-effect divergence is not fixed here). If
  the town rule is the no-flag rule the port already
  computes, there is no sheet-surface change to land: say
  so, refresh the stale "still unbound" comment at the
  site if touched, name the combat-context boundary, and
  close - do not wire `combat_sim` turn pools to the sheet
  pool inside this cycle (a separate G4 outcome needing its
  own scoping). If the town sheet shows x1.1 on the crafted
  saves, apply the bound at the implicated site so
  `capacity_max` display and the `_encumbrance` term share
  it for that surface; pin the crafted town capacity/pool/
  max and run `test_hero_card`, `test_save_corpus` and the
  saved-view sheet consumer showing the corrected values.
  A level-correlated read alone does not bind: the input
  must be identified (display context, or the static
  sheet-object setter from 2838's map), never fitted by
  level from the confounded points, never per-save
  constants.
- **Runtime identity is closed; one spare only.** The
  actor+0x1504 identity (2842) is not re-opened: no load-
  context re-reads, no actor-flag sampling as a capacity
  discriminator. A spare start may exercise one cast debit
  on the proven pool (2842's named limit) only if the sheet
  leg settles early and a cast is reachable in the same
  staged setup. Movement-cost derivation is not this
  cycle's outcome.
- **Spare starts** otherwise only for consumer acceptance
  of a landed fix; otherwise surrendered.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. Runtime scope derives afresh from AGENTS.md and
   the live STATE mode under standing authorization (native
   dynamic authorized in the current mode; the metadata
   estimate is not the authorization). Executable runtime
   only `runtime/disposable/work`; crafted saves only there
   and under `runs/<id>/`.
2. Rival predictions written before the loads they
   discriminate; native sheet reads in dependent order.
3. Conditional fix and consumer acceptance in the same
   outcome when bound; early review on acceptance or
   boundary.

## Verification and limits

`python tests/test_hero_card.py`, `python
tests/test_save_corpus.py`, the saved-view hero-sheet
consumer on a crafted save if the fix lands; plus `python
tools/validate_evidence.py` and workflow status. A gated-Tk
skip is not coverage.

Native sheet reads are captured observations for the staged
saves/contexts only; crafted saves are artificial. The
level-4 worn-effect divergence, the G3 level leg (C623
boundary and its reopening conditions), trigger time, class
model and unmeasured classes stay unchanged. Movement cost
per step stays measured-not-derived (2842). G3 remains
PARTIAL after this cycle in every outcome; G2's
native-comparison walking, integrated fresh start and
occupancy stay open. RL_24/P55/Diary (C8) and the
retaliation route stay parked.

Withdraw root and children before updates. No authoritative
or legacy writes, no push, no game data/PNGs/saves in
commits. Protect unrelated changes.

## Accounting

Cycle baseline **2842** (RE-C625 closed PARTIAL at five
starts, sixth planned start surrendered). Review baseline
**2842** (factual STATE high-water covered by the C625 r1
review). N = **6**, the workflow default min(6, 10 minus all
cycle starts). First possible start **2843**; review due
when the sixth start above 2842 is consumed (2848) or
earlier on acceptance/boundary.

## Close rule

At review this cycle closes honestly: COMPLETED only if the
per-context sheet rule is bound and, where the town surface
was wrong, fixed with the crafted town capacity/pool/max
pinned and consumer acceptance green (a proven town-match
with no surface to fix closes PARTIAL as a named boundary,
not completed). PARTIAL also if rivals stay tied, the
sheet-object flag/join remains the sole remainder, or a
discrepancy outside the bound rule is left for a successor.
No third native sheet experiment and no level fit in this
cycle.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
