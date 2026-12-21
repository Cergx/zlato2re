<!-- re-plan {"cycle_id":"RE-C625","revision":1,"status":"active","type":"investigation+gameplay integration: bind the capacity x1.1 branch behind the AP overload term (static flag source, then one pre-registered context-separating sheet read) and a runtime AP field with a debit-moving positive control; conditional term fix only on a rule reproducing every retained sheet point","global_milestone":"G3","baseline_iteration":2837,"review_baseline":2837,"N":6,"latest_review":"reviews/review-RE-C624-r2.md","cycle_hard_max":10,"next_iteration":2838,"review_by_iteration":2844,"review_by_exclusive":true,"review_due_after_iteration":2843,"planned_game_sessions":3,"game_sessions_max":6} -->
# RE-C625 r1/G3 - Bind the capacity branch behind the AP overload term, then fix the term only on a bound rule

[Review C624 r2](reviews/review-RE-C624-r2.md) · [C624 closure](reviews/archive/RE-C624/closure.json) · [C624 r2 final plan](reviews/archive/RE-C624/task-plan-r2.md) · [C624 r2 reports](reviews/archive/RE-C624/iteration-reports.md) · [AP pool-split evidence](evidence/rl5-c624-ap-pool-split-20261221.json) · [AP reproduction evidence](evidence/rl5-c624-ap-max-reproduction-20261221.json)

**Predecessor closed honestly.** RE-C624 closed PARTIAL at six
starts (2832-2837; four ceiling starts surrendered): the Journey
leg is accepted PORT_ONLY (2836: one uninterrupted refused-click
walk per window size, no second Go, steps 1..N exactly once), and
the AP max/pool split landed (2837: `action_points_max`
unpenalized = native 36/36/38 on crafted dword7/8/9; the overload
term now sits in a new `action_points` pool). What remains is
exactly the input to that term: the capacity bound it is computed
against. Native sheets show the x1.1 branch on at the three
level-20 crafted loads (capacity 44.0/46.2/48.4, current AP
32/34/38) and at the recorded combat-scene reads (slot1 52.8,
slot3 36.08), off at the level-4 control and the town reads
(Vertas 20.1, slot2 41.4). Level and display context are
confounded in every retained point, so no level fit is allowed.
The port still computes the term against the no-flag capacity
(`hero_card._encumbrance`), so its pool on the crafted saves is
28/30/34 against native current 32/34/38. Separately,
actor+0x1504 reads a constant 38 in all three 2837 loads (LIFE/
ENERGY chain controls match), so no runtime AP field with proven
identity exists yet; re-reading +0x1504 at load is closed.

## Outcome

One capacity/AP rule is either bound against every retained
sheet point and fixed at the implicated site (capacity display
and term share the bound; crafted pool 32/34/38 and max
36/36/38 pinned), or the leg ends as a named boundary with the
rival conditions and their predictions published and no port
change beyond the 2837 split. The level-4 point is used only at
its native effective inputs: its worn-effect divergence is the
C619/C623 boundary and is not this cycle's fix. Review on
acceptance or boundary after the bounded steps below; in any
case after the sixth start (2843). Unused starts surrendered.

- **Static classify first (no load).** Read the native capacity
  path: `FUN_1400c0ac` callers and the branch input (the port
  comments record an actor-flag x1.1 branch and a skill6>4 x1.5
  branch - identify who sets the flag, in sheet vs combat
  context), and the AP path: `FUN_1400c458` AP-max storage,
  recompute moments, and where the current pool is written.
  Table every retained sheet point (town no-flag: Vertas 20.1,
  slot2 41.4; combat x1.1: slot1 52.8, slot3 36.08; crafted
  level-20 x1.1: 44.0/46.2/48.4 with AP 32/36, 34/36, 38/38;
  level-4 no-flag) against each surviving rival condition
  (display context, flag source, level, skill6) with predicted
  capacity AND AP max/current per point.
- **Discriminating sheet read (pre-registered, at most one
  native-experiment start).** Before any load, record each
  surviving rival's predicted capacity/AP per staged save.
  Stage the separation in the disposable work runtime: the same
  hero/save read in the rival contexts (town sheet vs combat
  sheet) or a crafted save varying exactly one input, so rival
  predictions differ by >=2 AP or >=1.0 capacity. Read capacity,
  AP max and AP current from the sheet; record displayed vs
  port-computed at native effective inputs. A second native
  start is spent only if exactly two rivals survive the first
  and disagree on a staged prediction - never a third.
- **Runtime AP identity (only with a moving-field proof).**
  Identify the field that changes by exactly a known admitted
  AP debit (cast/action in combat, where the cast-time binding
  held), with the debit as positive control, then follow that
  same field into the load context. actor+0x1504 at load is
  closed by 2837 (constant 38, stable 60 s, chain controls
  match). If no debit-moving field is found in the bounded
  starts, the identity stays a named boundary; a sheet-bound
  capacity rule may still land without it, and the pool claim
  then stays sheet-scoped.
- **Conditional fix only on a bound rule.** Bound = one rule
  reproduces capacity, AP max and AP current at every retained
  point at native effective inputs (level-4 at its native
  tuple; base slots and Vertas as regressions). Apply it at the
  implicated site so `capacity_max` and the `_encumbrance`
  term use the same bound; never fit by level from the two
  confounded points, never per-save constants. Pin dword7/8/9
  max 36/36/38 AND pool 32/34/38; run `test_hero_card`,
  `test_save_corpus`, and the saved-view sheet consumer on a
  crafted save showing the corrected pool and capacity.
  The saved-view consumer is `replay/input_play.py`: its hero
  summary (`_derived` dict, line ~954) carries only
  `action_points_max` (read at line ~3784), so delivering the
  new `action_points` field to that summary is part of the
  acceptance - a landed pool that never reaches the consumer
  does not count.
  Unbound: no port change, early review.
- **Spare starts** only for consumer acceptance of a landed
  fix; otherwise surrendered.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. Runtime scope derives afresh from AGENTS.md and the
   live STATE mode under standing authorization (native dynamic
   authorized in the current mode; the metadata estimate is not
   the authorization). Executable runtime only
   `runtime/disposable/work`; crafted saves only there and
   under `runs/<id>/`.
2. Static classification first; rival predictions written
   before the loads they discriminate.
3. Native sheet read(s) in dependent order; runtime-field
   proof only with its debit positive control.
4. Conditional fix and consumer acceptance in the same outcome
   when bound; early review on acceptance or boundary.

## Verification and limits

`python tests/test_hero_card.py`, `python
tests/test_save_corpus.py`, the saved-view hero-sheet consumer
on a crafted save if the fix lands; plus `python
tools/validate_evidence.py` and workflow status. A gated-Tk
skip is not coverage.

Native sheet reads are captured observations for the staged
saves/contexts only; crafted saves are artificial. AP pool
claims stay sheet-scoped unless the runtime identity leg lands.
Post-fix level-4 pair, recorded separately and never mixed:
port current/max **27/38** against native **20/32** (operator
verification after 2837; the port max is the unpenalized value
and the native applies its own worn-effect gating) - this is the
C619/C623 worn-effect boundary, not parity and not this
cycle's fix. The level-4 worn-effect divergence, the G3 level leg (C623
boundary and its reopening conditions), trigger time, class
model and unmeasured classes stay unchanged. G3 remains
PARTIAL after this cycle in every outcome; G2's native-
comparison walking, integrated fresh start and occupancy stay
open. RL_24/P55/Diary (C8) and the retaliation route stay
parked.

Withdraw root and children before updates. No authoritative or
legacy writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## Accounting

Cycle baseline **2837** (RE-C624 closed PARTIAL at six starts,
four surrendered). Review baseline **2837** (factual STATE
high-water covered by the C624 r2 review). N = **6**, the
workflow default min(6, 10 minus all cycle starts). First
possible start **2838**; review due when the sixth start above
2837 is consumed (2843) or earlier on acceptance/boundary.

## Close rule

At review this cycle closes honestly: COMPLETED only if the
capacity rule is bound and the term fixed with the crafted
pool/max pinned and consumer acceptance green (the runtime
identity may remain a named boundary only if the sheet rule is
bound without it and the claim is sheet-scoped); PARTIAL if
rivals stay tied, the runtime identity is the sole remainder
left unproven, or a discrepancy outside the bound rule is left
for a successor. No third native experiment and no level fit
in this cycle.

Count failed and interrupted starts against the hard maximum.
Repair local problems and pivot within scope. Stop immediately
for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean
up, update STATE/NEXT, finish and commit locally.
