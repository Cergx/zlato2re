<!-- re-plan {"cycle_id":"RE-C624","revision":2,"status":"active","type":"revise_approach: Journey acceptance close-out (one uninterrupted refused-click walk, exactly-once, both sizes, no second Go) + AP-max encumbrance discrimination with full native/port comparable-field table and conditional bound-mechanism fix","global_milestone":"G2+G3","baseline_iteration":2831,"review_baseline":2835,"N":6,"latest_review":"reviews/review-RE-C624-r1.md","cycle_hard_max":10,"next_iteration":2836,"review_by_iteration":2842,"review_by_exclusive":true,"review_due_after_iteration":2841,"planned_game_sessions":6,"game_sessions_max":8} -->
# RE-C624 r2/G2+G3 - Close the Journey proof in one run, then discriminate the AP-max encumbrance discrepancy (36/36/38 native vs 28/30/34 port) with a full comparable-field table

[Review C624 r1](reviews/review-RE-C624-r1.md) · [r1->r2 revision](reviews/archive/RE-C624/revision-r1-to-r2.json) · [C624 r1 final plan](reviews/archive/RE-C624/task-plan-r1.md) · [C624 r1 reports](reviews/archive/RE-C624/iteration-reports-r1.md) · [C623 closure](reviews/archive/RE-C623/closure.json)

**r1 ACCEPTED as executed (2832-2834, all completed),
outcome not yet met; 2835 (completed, AP
reproduction/table) finished before this revision was
applied and is preserved here - review baseline 2835.**
Diary continuity across travel
is proven (empty before the walk; one row 482 equal
mid-walk/arrival/open/close; page 5224 close asserted).
The direct left-click route's Go-no-invocation is
proven by an independent counter read only after
arrival/open/close, failing the same late mutation at
both supported sizes (2834 fixed the 2833 proof defect;
red control reproduced, both sizes green clean, file
7 OK). What no single run has yet shown: the ORIGINAL
walk after a refusal, with no second Go, executing
exactly once through live timer firings to arrival and
close - at both window sizes. That missing assertion
belongs to this same acceptance pass (first remaining
r2 start, 2836),
not a new cycle and not a test-only revision chain.

**New main milestone (operator-directed).** On
`runs/re-2782/crafted-dword7.sav` / `dword8` / `dword9`
the native sheet AP max is 36/36/38 but port
`hero_card` gives 28/30/34; the seven main stats, LIFE
and AC match. Zeroing `_encumbrance` in a separate test
process yields 36/36/38 - diagnostic only: it localizes
the gap to the port encumbrance term and does NOT prove
the native has no penalty. Disabling the penalty or
fitting the formula is forbidden. Static leads (leads
only): `_encumbrance` sums template `weight_units *
amount` over wallet + worn (instance overrides unread)
against the no-actor-flag capacity branch, while
combat-scene sheet reads are recorded carrying the
actor-flag x1.1 branch; `ap_value` documents a native
branch zeroing the term. Rivals to discriminate:
weight source, capacity branch, AP recompute
timing/displayed-vs-saved, units, display-context
zeroing.

Re-baselined execution: 2835 reproduced the table -
port AP max 28/30/34 = native sheet max 36/36/38 minus
the overload term; native capacity equals the port
x1.1-flag capacity 44.0/46.2/48.4 (3/3); native current
AP = max - term (32/34/38); LIFE/ENERGY/AC/weight and
effective stats match at level 20; level-4 control
separate discrepancies recorded (evidence
`rl5-c624-ap-max-reproduction-20261221.json`). Remaining
on this leg: the pre-registered runtime-AP experiment,
classify, and the conditional fix only on a bound
mechanism.

## Outcome

milestone 1 closes the Journey proof in one continuous
production-panel run per size; milestone 2 either binds
the AP-max mechanism and fixes it at the implicated
site with the full comparison green, or ends as a named
boundary with the full comparable-field table published
and no port claim. Review is due after the sixth start
above 2835 (2841) or earlier on acceptance/boundary;
at that review RE-C624 closes honestly (see Close rule).
Unused starts are surrendered, not transferred.

- **Journey close-out (first remaining start, 2836).**
  Parameterize
  `test_refused_click_preserves_the_scheduled_walk` at
  both sizes (1440x1040, 1280x720). After the refused
  click issue NO second Go: follow the original
  motion's live `after` firings (update loop) through
  arrival, page 5224 open and 568 close; journal step
  index/walker per firing and assert exactly one
  contiguous monotonic step run, each after-id retired
  exactly once, no replacement token, both selectors,
  walk owner and map image unchanged except progress,
  diary empty before and equal from mid-walk on.
  Earned Kotar rows (money x1000 / bracelet x1, Journal
  entry) visible in the same run. A reproduced defect
  is fixed minimally in the selector/motion path in
  this start (RED/GREEN). Green here ACCEPTS the
  Journey leg; no further Journey start in r2 absent a
  reproduced defect.
- **AP reproduction + full comparable table (done
  2835; do not redo absent a contradiction).** Reproduce
  native 36/36/38 vs port 28/30/34 on dword 7/8/9
  (retained sheet evidence, or a fresh native capture
  in the disposable runtime if not sheet-readable).
  Per save, decompose port inputs: weight split
  (wallet/worn, template/instance), capacity under
  both flag branches, encumbrance term, AP stages.
  Table native sheet vs port for dword 7/8/9 AND
  control `runs/re-2801-crafted-level4.sav` vs
  `runs/re-2801/sheet.png`: every sheet field
  `hero_card` computes (effective seven, LIFE, pools
  where shown, AP max, AC, capacity, resists, weapon,
  crit, skills) as match/discrepancy with values.
  Extra discrepancies:recorded and triaged same start;
  fixed only if the bound AP mechanism implicates
  them, else named for a successor. No test weakening.
- **Discriminating native experiment (pre-registered).**
  Before any load, record each rival's predicted AP
  max AND displayed capacity per staged save. Stage
  saves in the disposable work runtime varying one
  input at a time (backpack weight, worn weight) so
  rival predictions differ by >=2 AP. Read AP/capacity
  at load, after a recompute trigger the route admits
  (equip/unequip or drop/pickup), after reload, and
  from a menu resave; record displayed vs saved vs
  port-computed. Timing/stale-AP and display-context
  zeroing are explicit rivals, not afterthoughts.
- **Classify statically or discriminate once (bounded).**
  Read the native AP path (`FUN_1400c458` callers:
  weight/capacity/zeroing-branch inputs; `FUN_1400c0ac`
  flag source sheet vs combat; AP-max storage and
  recompute moments), or at most one further
  discriminating load if exactly two rivals survive
  and disagree on a staged prediction. At most two
  native-experiment starts for this leg; rivals still
  tied after them = boundary, no port change, no third
  experiment in this cycle.
- **Conditional fix only on a bound mechanism.** Bound
  = one rule reproduces dword 7/8/9 (36/36/38), the
  level-4 control table, and the previously matching
  capacity/AP points as regressions. Fix at the
  implicated site (weight source, capacity branch
  choice, or an evidence-shown timing model); never
  zero the term, per-save constants, or fitted
  thresholds. Pin dword 7/8/9 AP; run `test_hero_card`,
  `test_save_corpus` and the saved-view consumer
  showing the corrected AP max. Unbound: no port
  change, request early review.
- **Spare start (2841)** only if the fix landed and its
  consumer acceptance is the sole remainder; otherwise
  surrendered.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Runtime scope derives afresh from
   AGENTS.md and the live STATE mode under standing
   authorization (native dynamic authorized; see plan
   metadata estimate - it is not the authorization).
   Executable runtime only `runtime/disposable/work`;
   crafted saves only there and under `runs/<id>/`.
2. Journey close-out first (one start, both sizes, one
   run per size, no joining observations across runs).
3. AP leg in dependent order: reproduce/table ->
   pre-registered experiment -> classify/second
   discrimination -> conditional fix. Rival predictions
   are written before the loads they discriminate.
4. Request early review on acceptance (Journey green +
   AP bound-and-fixed, or AP bound as a native boundary
   with table complete) or on the AP boundary (rivals
   tied after the bounded experiments); no port claim
   without a bound mechanism. Review after 2841 in any
   case; unused starts surrendered.

## Verification and limits

Journey: `python tests/test_journey_actor_marker.py`
(both sizes in the close-out run); adjacent Journey
suites only if the selector/motion path changes.
AP: `python tests/test_hero_card.py`,
`python tests/test_save_corpus.py`, the saved-view
hero-sheet consumer on a dwarf save if the fix lands;
plus `python tools/validate_evidence.py` and workflow
status. A gated-Tk skip is not coverage.

Journey side PORT_ONLY (withdrawn panel, calculated
state). AP side distinguishes native sheet reads
(captured, disposable runtime), calculated port values,
and unbound rivals; crafted saves are artificial.
G2 and G3 remain PARTIAL after this cycle in every
outcome: native-comparison walking / integrated fresh
start / occupancy (G2) and the closed G3 level-leg
boundary (C623 review stands; trigger time not
re-opened), class model and unmeasured classes (G3)
stay open. RL_24/P55/Diary (C8) and the retaliation
route stay parked.

Withdraw root and children before updates. No
authoritative or legacy writes, no push, no game
data/PNGs/saves in commits. Protect unrelated changes.

## Accounting

Cycle baseline **2831** preserved (RE-C623 closed at
three starts, fourth surrendered). Review baseline
**2835** (factual STATE high-water covered by this
review). N = **6**, the workflow default
min(6, 10 minus all cycle starts): 4 consumed (2832-
2835, preserved verbatim above), 6 ceiling remaining.
First possible start **2836**; review due when the
sixth start above 2835 is consumed (2841) or earlier
on acceptance/boundary.

## Close rule

At the r2 review RE-C624 closes in every outcome:
COMPLETED only if the Journey close-out is green and
the AP leg is bound-and-fixed (or bound as a native
boundary with the full comparable table published and
no port claim); PARTIAL if the AP leg ends unbound, a
Journey defect remains open, or a comparison
discrepancy outside the bound mechanism is left for a
successor. The last ceiling start is not spent on a
third AP experiment or a test-only Journey revision
without a genuinely new evidence type named by the
closing review - that is successor work.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
