# Review RE-C624 r2 - Journey close-out accepted in one run at both sizes; AP max/pool split fixed from four native sheets, but the capacity x1.1 branch, the runtime AP field identity and the level-4 worn-effect divergence stay unbound - close RE-C624 PARTIAL (6 of 10 cycle starts used, 4 surrendered) and select RE-C625/G3 for the capacity-branch discrimination

**Verdict: ACCEPT 2832-2837 as executed and recorded within their
stated scopes, corrections included; the Journey leg is ACCEPTED
(2836 closes the last named proof gap), and the operator-directed
AP-max discrepancy is fixed at its implicated site (2837), but the
cycle does NOT close completed: the r2 close rule reserves
COMPLETED for a bound-and-fixed AP leg, and the capacity bound
that computes the overload term is still unbound, so on the same
crafted saves the port's new current pool (28/30/34) still differs
from the native current AP (32/34/38) even though its maximum now
matches (36/36/38). Decide close_partial: RE-C624 closes PARTIAL
at revision 2 (6 unique starts 2832-2837, all completed; no
failed, interrupted or unfinished starts; the four remaining
ceiling starts 2838-2841 are surrendered, not transferred).
Successor RE-C625/G3 (N=6, baseline/review baseline 2837) takes
the capacity-branch condition and the runtime AP identity as one
bounded discrimination; the level-4 worn-effect divergence stays
the C619/C623 boundary and is not re-opened. G2 and G3 both stay
PARTIAL. No user action required.**

Note on the assignment premise: r2's interval consumed two starts
(2836-2837) above review baseline 2835; six is the whole-cycle
count. This is an early review on Journey acceptance plus the AP
boundary reached by 2837, per the r2 plan's early-review rule.

## What is actually achieved (2832-2837)

- Journey leg (2832-2834 r1, 2836 r2): diary continuity across
  travel (empty before the walk, one row 482 equal mid-walk,
  arrival, page open and close; page 5224 close asserted); the
  direct left-click route proven Go-free by an independent
  counter read only after arrival/open/close, its proof defect
  reproduced and fixed at both sizes (2834); and 2836 closes the
  remaining shape in ONE run per size (1440x1040, 1280x720): after
  the refused click NO second Go is issued, the original motion
  is followed through its live timer chain, the motion's own
  event log holds step events 1..N exactly once with no failure
  event, pending journey callbacks stay <= 1 at every sampled
  update, and the earned Kotar core fields are equal at farewell
  and page open. Full file 7 tests OK; no port defect reproduced,
  no Journey code change in r2. The Journey leg is accepted
  within its PORT_ONLY (calculated, native walking not claimed)
  scope.
- AP reproduction (2835): port AP max 28/30/34 = native sheet max
  36/36/38 minus the overload term; native capacity equals the
  port x1.1-flag capacity 44.0/46.2/48.4 (3/3); native current AP
  = max - term (32/34/38); LIFE/ENERGY/AC/weight and effective
  stats match at all three level-20 loads; level-4 control
  discrepancies recorded, not parity.
- AP experiment and fix (2837): own native loads of crafted
  dword7/8/9 reproduce the actor chain (LIFE 63/67/71, ENERGY
  47/50/50 match the sheets - the positive control), but
  actor+0x1504 reads 38 in all three loads, stable over 60 s, so
  none of the three pre-registered predictions was confirmed and
  that field's identity in the load context is unresolved (the
  earlier cast-time binding does not transfer). Joining the four
  native sheets (three level-20 plus the level-4 control):
  max - current = the overload term at every point, computed with
  the sheet's own capacity (x1.1 at level 20, no-flag at level
  4), and the shown max equals the unpenalized ap_value at the
  three level-20 points; the level-4 max difference is the
  already-recorded worn-effect divergence. Port fix (committed
  cbe02fc11): `action_points_max` is now unpenalized and a new
  `action_points` pool carries the term; test_hero_card 17 OK and
  the adjacent viewer sheet-summary test OK.

## Independent check performed

Workflow status (RE-C624 r2, counted 2832-2837, no
unfinished/unreported), REPORTS 2832-2837, the r2 plan, evidence
2835-2837 re-read whole, STATE through Iteration 2837, and static
reads of the 2836 refused-click journal/event-log assertions in
`tests/test_journey_actor_marker.py` (same motion object, chunks,
after-id contiguity, pending <= 1, step events 1..N, earned-core
equality - all live assertions, not constants) and of the 2837
port change in `replay/hero_card.py` (`derived_stats` now returns
`action_points_max` with a zero term and `action_points` with the
caller's term; `_encumbrance` still computes that term against
the no-flag capacity). No tests, game or builds run by the
reviewer; the parent runs checks after the owners finish.

## Qualifications and boundaries that stay

- **The pool is not yet native-equal on the crafted points.**
  Because `_encumbrance` keeps the no-flag capacity while the
  native term at level 20 uses the x1.1 capacity, the port pool
  on dword7/8/9 is 28/30/34 against native current 32/34/38. The
  2837 fix is exactly the max/pool split; the capacity branch
  condition (on at the three level-20 sheets and at the recorded
  combat-scene reads, off at level 4 and at the town Vertas/
  slot2 reads) is unbound, and fitting it by level from two
  points is forbidden: level and display context are confounded
  in the retained points.
- **Runtime AP identity is unresolved.** actor+0x1504 = 38 for
  all three loads cannot discriminate sheet current 32/34/38;
  re-reading that field in the load context is closed as a
  route. A successor runtime-AP claim needs a field proven to
  move by a known AP debit in a context where the debit is
  admitted (combat/cast), followed into the load context - a
  genuinely new evidence type, not a third read of +0x1504.
- **Level-4 divergence is not parity and not re-opened.** LIFE
  39/45, ENERGY 34/44, AP 32/27, capacity 35.6/36.4, AC 12/13 on
  the level-4 control remain the C619 worn-effect divergence;
  the C623 level-leg boundary and its reopening conditions
  stand unchanged. The level-4 sheet may be used in C625 only as
  a capacity-branch point with native effective inputs, never as
  a claim that the worn-effect gate is fixed.
- Journey side stays PORT_ONLY (withdrawn panel, calculated
  state); G2 stays PARTIAL (native-comparison walking,
  integrated fresh start, occupancy open). Crafted dword7/8/9
  and the level-4 control are artificial saves. G3 stays
  PARTIAL.

## Cycle disposition

RE-C624 closes PARTIAL at revision 2. The verbatim final plan
(r2) and active reports (2832-2837, including the preserved r1
revision history in the plan metadata) are archived under
`reviews/archive/RE-C624/` (`task-plan-r2.md`,
`iteration-reports.md`, `closure.json`) before any live-file
replacement; REPORTS is reset to the RE-C625 header only after
the archives verify. Default applies this with
`verify-transition` + `activate` and dispatches the reporter for
RE-C624 (the one genuinely closed cycle).

## Next coherent outcome (RE-C625/G3, N=6, baseline/review baseline 2837)

Bind the capacity branch that computes the overload term, and
with it the runtime AP identity, then fix the term at the
implicated site only on a bound rule. Early review on acceptance
or on the boundary (rivals still tied after the bounded static
read plus two native-experiment starts); unused starts are
surrendered. No third AP experiment, no level-only fit, no
re-read of actor+0x1504 in the load context as a discriminator.

1. **Static classify first (no load).** Read the native capacity
   path (`FUN_1400c0ac` callers and the flag/branch input -
   actor flag 0x2000 x1.1 branch in the port comments - who sets
   it, sheet vs combat context) and the AP path (`FUN_1400c458`
   AP-max storage and recompute moments), against every retained
   sheet point: town no-flag (Vertas 20.1, slot2 41.4), combat
   x1.1 (slot1 52.8, slot3 36.08), crafted level-20 x1.1
   (44.0/46.2/48.4), level-4 no-flag. Name the surviving rival
   conditions (context, flag source, level, skill6) with each
   rival's predicted capacity AND AP max/current per point
   before any load.
2. **One discriminating sheet experiment (pre-registered).** If
   exactly the confounded rivals (level vs context vs flag)
   survive, stage ONE native comparison that separates them -
   the same hero/save read in the rival contexts, or a crafted
   save varying exactly one input - with predictions differing
   by >=2 AP or >=1.0 capacity, recorded before the load. Read
   capacity, AP max and AP current from the sheet in the
   disposable work runtime under standing authorization derived
   afresh at `begin`.
3. **Runtime AP identity, only with a moving-field proof.** Find
   the field that changes by exactly a known admitted AP debit
   (cast/action in combat, where the cast-time binding held),
   then follow that same field into the load context. The 2837
   load-context constant (+0x1504 = 38, stable 60 s, LIFE/
   ENERGY controls matching) is the negative to beat: a new
   claim needs the debit-moving positive control first.
4. **Conditional fix only on a bound rule.** Bound = one
   capacity/AP rule reproduces every retained sheet point
   (capacity, AP max, AP current) at the native effective
   inputs, with the level-4 point taken at its native effective
   tuple (its worn-effect divergence is the C623 boundary, not
   this cycle's fix). Apply that rule at the implicated site so
   `capacity_max` display and the `_encumbrance` term use the
   same bound; pin dword7/8/9 max 36/36/38 AND pool 32/34/38,
   run `test_hero_card`, `test_save_corpus` and the saved-view
   sheet consumer on a crafted save showing the corrected pool
   and capacity. Unbound: no port change beyond the 2837 split,
   early review, close honestly.
5. **Spare starts only for consumer acceptance** of a landed fix;
   otherwise surrendered at acceptance/boundary review.

Runtime scope derives afresh from AGENTS.md and the live STATE
mode at `begin` under standing authorization (native dynamic
authorized in the current mode); planned loads (an estimate, not
the authorization) are the sheet reads in step 2, inside
`runtime/disposable/work` only. No authoritative/legacy writes;
crafted saves only there and under `runs/<id>/`. The G3 level
leg, trigger time, RL_24/P55/Diary (C8) and the retaliation
route stay closed/parked.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.

## RESULTS_RU content for the reporter (RE-C624)

Required coverage, 60-120 Russian words: cycle/range RE-C624,
2832-2837, closed PARTIAL; goal Journey close-out plus the
AP-max discrepancy; concrete result - the refused-click walk is
now proven in one run per window size (same timer chain, no
second Go, every step exactly once, diary unchanged across
travel), and the port's AP maximum is corrected to the native
36/36/38 on the crafted saves with the overload term moved to
the current pool; main limitation - the capacity branch behind
the term and the runtime AP field stay unbound, so the port
current pool on those saves (28/30/34) still differs from the
native current (32/34/38), and the level-4 control remains the
recorded worn-effect divergence, not parity; say explicitly that
no new gameplay route was added (Journey acceptance is a
PORT_ONLY proof in the withdrawn panel; the AP change corrects
calculated sheet values). Reference this review.
