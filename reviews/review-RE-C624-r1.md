# Review RE-C624 r1 - three starts executed (2832-2834); diary continuity, left-click counter and its proof defect are closed, but exactly-once-after-refusal at both sizes is still unobserved in one run, and the operator-directed AP-max discrepancy (native 36/36/38 vs port 28/30/34 on crafted dword 7/8/9) is now the cycle's next milestone - revise_approach to RE-C624 r2 in-cycle (3 of 10 cycle starts consumed, starts preserved)

**Verdict: ACCEPT 2832-2834 as executed and recorded within
their stated scopes, corrections included; the r1 outcome
is NOT yet met (one named Journey assertion shape remains),
and RE-C624 does not close. Decide revise_approach:
RE-C624 stays open as r2 with N=6 (workflow default
min(6, 10-3); review baseline 2834, the factual STATE
high-water), baseline 2831 preserved, starts 2832-2834
preserved verbatim, no reporter and no cycle close.
r2 first closes the remaining Journey acceptance shape
in one start, then takes the operator-directed AP-max
hero-card investigation as its main milestone with a
full comparable-field table, a pre-registered
discriminating native experiment, and a port fix only
on a bound mechanism. Early review on acceptance or on
the AP boundary; at the r2 review the cycle closes
honestly in every outcome (completed only if the Journey
pass closes and the AP leg is bound-and-fixed, or the
AP comparison closes with the mechanism bound as a
native boundary and no port claim; partial otherwise).
G2 and G3 both stay PARTIAL. No user action required.**

## What is actually achieved (r1 interval, three starts)

- Iteration 2832 (completed): diary continuity moved
  into the refused-click test
  (`evidence/rl5-c624-diary-continuity-20261221.json`):
  diary sampled before travel (empty), mid-walk after
  the refusal, at arrival, at page open and after close;
  measured shape is empty before, then exactly one root
  (482) and one row equal at mid/arrival/open/close.
  Page 5224 close asserted. The first assertion shape
  (before == arrival) failed honestly on the empty
  pre-walk diary and was corrected to the measured
  shape without weakening (both halves asserted).
- Iteration 2833 (completed): the direct left-click
  route got an independent counter - the Go button's
  own Tcl command wrapped before the click
  (`evidence/rl5-c624-left-click-counter-20261221.json`);
  page closed and diary equal at arrival/open/close.
- Iteration 2834 (completed): an audit found the
  proof defect in 2833 - `go_calls` was copied right
  after the click, before `_wait_page`, so a late Go
  invocation would pass uncounted; a late
  `root.after_idle` record reproduced it (old shape
  green). Fixed: the named `counted_go` wrapper, widget
  identity and registered-command preservation are read
  only after arrival, page open and close; the same
  mutation now fails at BOTH supported sizes
  (1440x1040, 1280x720), mutation removed both green,
  full file 7 tests OK
  (`evidence/rl5-c624-go-counter-late-read-20261221.json`).
  `HiddenJourney` geometry is parameterized, default
  the supported 1440x1040 (was 1280x1040, neither
  supported size).

## Independent check performed

Workflow status (RE-C624 r1, counted 2832-2834,
remaining_in_cycle 7, no unfinished/unreported),
REPORTS 2832-2834, the r1 plan, the three evidence
records, STATE through Iteration 2834, and static reads
of `tests/test_journey_actor_marker.py` (refused-click,
live-timer/second-Go and direct-left-click shapes) and
`replay/hero_card.py` / `replay/alt_factor.py` (the
encumbrance and capacity inputs below). No tests, game
or builds run by the reviewer.

Static findings that shape r2:

- **Exactly-once after refusal in one continuous run
  is still unobserved.** `test_live_timer_and_second_go`
  (2732) proves one firing reschedules exactly once
  with the old timer retired, and that a second Go
  replaces the walk cleanly - but no refusal is injected
  in that run. `test_refused_click_preserves_the_
  scheduled_walk` (2832) proves the refusal leaves the
  scheduled fields unchanged synchronously, then issues
  a second Go before waiting for the page. No single
  run follows the ORIGINAL walk, after a refusal and
  with no second Go, through live timer firings to
  arrival and close. That was the r1 outcome's first
  bullet; it remains open and is r2's first milestone
  (one start, both sizes, step journal - a missing
  assertion belongs to the same acceptance pass, not a
  new cycle).
- **Both-size coverage is on the direct route only.**
  The refused-click and live-timer tests run at the
  default 1440x1040; 2834's evidence states this limit
  plainly. The r1 consumer acceptance required all of
  it at both sizes. Parameterizing the refused-click
  test is mechanical (the direct route shows the shape).
- **The AP-max discrepancy is operator-directed and
  reproduced on the record, mechanism unbound.** On
  `runs/re-2782/crafted-dword7.sav` / `dword8` /
  `dword9` the native sheet AP max is 36/36/38 while
  port `hero_card` gives 28/30/34; the seven main
  stats, LIFE and AC match. Replacing `_encumbrance`
  with zero in a separate test process yields 36/36/38
  exactly - that localizes the gap to the port
  encumbrance term and proves nothing about the native
  rule (it does NOT show the native has no penalty).
  Static leads, recorded as leads only:
  `hero_card._encumbrance` (replay/hero_card.py:655)
  sums template `weight_units * amount` over wallet +
  worn (instance weight overrides unread) and takes
  capacity from the no-actor-flag branch of
  `capacity_value`, while its own comment (line 492)
  records combat-scene sheet reads carrying the
  actor-flag x1.1 branch. `alt_factor.encumbrance_term`
  is `(weight - capacity) // 10` floored at 0, and
  `ap_value` documents a native branch that zeroes the
  term. Rival mechanisms - weight source, capacity
  branch, AP recompute timing/stale saved value, units,
  param_2 zeroing at display - are exactly what r2's
  discriminating experiment must separate. Disabling
  the penalty or fitting the formula is forbidden.

## Qualifications and boundaries that stay

- PORT_ONLY on the Journey side throughout: withdrawn
  production panel, calculated state, no native walking
  claimed. The diary rows are the port's calculated
  rows. G2 stays PARTIAL (native-comparison walking,
  integrated fresh start, occupancy open).
- The G3 level leg stays closed as a boundary per the
  C623 review; nothing in r2 reopens it (the AP leg is
  a different quantity - derived AP max, not the sheet
  effect gate). Trigger time is not re-opened.
- Crafted dword 7/8/9 and the crafted level-4 control
  are artificial saves, not admitted game states; their
  sheet values are native observations for those saves
  only. The zeroed-encumbrance probe is a diagnostic in
  a separate process, never a port claim.
- No user action was ever required.

## Cycle disposition

RE-C624 does not close at this review. The r1 plan
revision and the pre-revision reports (2832-2834) are
archived verbatim under `reviews/archive/RE-C624/`
before any live-file edit, with a revision record
declaring `cycle_closed:false`; REPORTS is not reset -
only its header metadata advances to revision 2 (review
baseline 2834, N=6), preserving every start and report.
Default applies this with `revise`, never `activate`;
no reporter runs for a superseded revision.

## Next coherent outcome (RE-C624 r2/G2+G3, N=6, baseline 2831 preserved, review baseline 2834)

Close the Journey proof in one acceptance start, then
discriminate the AP-max mechanism. Early review on
acceptance or on the AP boundary, and in any case after
the sixth start above 2834 (2840); at that review
RE-C624 closes honestly - the remaining ceiling start
is not spent on a third AP experiment or a test-only
Journey revision without a genuinely new evidence type
named by the closing review (that would be a successor).

1. **Journey acceptance close-out (first start).**
   Parameterize `test_refused_click_preserves_the_
   scheduled_walk` at both supported sizes; after the
   refusal issue NO second Go - follow the original
   motion's live timer firings to arrival, page 5224
   open and close, journalling step index/walker per
   firing: exactly one contiguous monotonic step run,
   each after-id retired exactly once, no replacement
   token, selectors/owner/image unchanged except walk
   progress, diary equal from mid on (empty before).
   Earned Kotar consumer rows (money x1000, bracelet x1,
   Journal entry) visible in the same run. A reproduced
   defect (refusal replaces/duplicates/restarts the
   walk) is fixed minimally in the selector/motion path
   in this same start, RED-before/GREEN-after. If green,
   the Journey leg is ACCEPTED and no further Journey
   start is spent in r2 absent a reproduced defect.
2. **AP-max reproduction and full comparable-field
   table.** Reproduce 36/36/38 (native sheet) vs
   28/30/34 (port) on dword 7/8/9 from retained evidence
   or a fresh native sheet capture in the disposable
   runtime if the retained record is not sheet-readable.
   Decompose port inputs per save (weight by source:
   wallet vs worn, template vs instance; capacity both
   flag branches; encumbrance term; ap stages). Publish
   the full native-sheet vs port comparison for dword
   7/8/9 AND the control `runs/re-2801-crafted-level4.sav`
   vs `runs/re-2801/sheet.png`: every field the sheet
   shows that `hero_card` computes (effective seven,
   LIFE, EP/pools where shown, AP max, AC, capacity,
   resists, weapon, crit, skills) as match/discrepancy
   with values. Discrepancies outside the AP hypothesis
   are recorded and triaged in the same start - fixed
   only if the bound AP mechanism implicates them,
   otherwise named for a successor; no existing test is
   weakened to fit.
3. **Pre-registered discriminating native experiment.**
   Name the rivals (weight source, capacity branch,
   recompute timing/stale displayed-vs-saved AP,
   units, display-context zeroing) and each rival's
   predicted AP max AND displayed capacity per staged
   save BEFORE any load; stage saves (disposable work
   runtime, standing authorization) that vary one input
   at a time - backpack weight, worn weight - across
   the encumbrance threshold by >=2 AP between rivals.
   Read AP max/capacity at load, after a recompute
   trigger (equip/unequip or drop/pickup as the route
   admits), after reload, and from a menu resave;
   record displayed vs saved vs port-computed values.
4. **Classify or discriminate once more (bounded).**
   Read the native AP path statically (`FUN_1400c458`
   and its callers in Server: who passes weight,
   capacity, the zeroing branch; `FUN_1400c0ac` flag
   source in sheet vs combat context; where AP max is
   stored and when recomputed) against the experiment
   result, OR run at most one further discriminating
   load if exactly two rivals survive and disagree on
   a staged prediction. At most two native-experiment
   starts for this leg in r2; if rivals still tie after
   them, the leg ends as a boundary - no port change,
   no third experiment, early review.
5. **Conditional port fix, only on a bound mechanism.**
   A mechanism binds only if one rule reproduces every
   point: dword 7/8/9 = 36/36/38, the level-4 control
   table, and the previously matching capacity/AP
   points (base slots; Vertas 20.1 class points) as
   regressions. Apply that one rule at the implicated
   site (`_encumbrance` weight/capacity inputs, the
   derived-stats call, or a timing model the evidence
   actually shows) - never by zeroing the term,
   per-save constants or formula fitting. Re-pin/add
   AP pins for dword 7/8/9 and run adjacent suites
   (`test_hero_card`, `test_save_corpus`, the saved-view
   consumer showing the corrected AP max). Unbound:
   make no port change and request early review.
6. **Spare start (2840) only** if the fix in 5 landed
   and its consumer acceptance is the sole remainder;
   otherwise surrendered at early review/closure.

Runtime scope derives afresh from AGENTS.md and the
live STATE mode at `begin` under standing authorization
(STATE mode `USER_AWAY_RUNTIME_ALLOWED`, native dynamic
authorized); planned native loads (an estimate, not the
authorization) are the sheet captures in 2-4, roughly
2-6 loads inside the disposable work runtime. No
authoritative/legacy writes; crafted saves only in the
disposable runtime and `runs/<id>/`.

## Close rule

Request early review on Journey acceptance + AP
acceptance (bound mechanism fixed and green) or on the
AP boundary (comparison complete, rivals tied or
experiment route exhausted, no port claim). Otherwise
review after 2840. At that review RE-C624 closes:
COMPLETED only if the Journey close-out is green and
the AP leg is bound-and-fixed (or bound as a native
boundary with the full table published); PARTIAL if the
AP leg ends unbound, a Journey defect remains open, or
a comparison discrepancy outside the bound mechanism
is left for a successor. Unused starts are surrendered.

## User assistance

None required. UA-C023-ATTACH remains deferred and
optional.

## Re-baseline addendum (2026-12-21, before revise applies)

Iteration 2835 finished (completed) after the first
r1-to-r2 receipt was written but before it was applied:
the AP-max reproduction and full native/port comparable
table (`evidence/rl5-c624-ap-max-reproduction-20261221.json`).
At level 20 the port AP max 28/30/34 equals the native
sheet max 36/36/38 minus the overload term; the native
capacity equals the port x1.1-flag capacity
44.0/46.2/48.4 on all three loads; native current AP
equals max minus the term (32/34/38); LIFE, ENERGY, AC,
weight and effective stats match; the level-4 control
discrepancies are separate and recorded. The next
native experiment (runtime actor AP vs sheet at the
same load, three named predictions) is pre-registered
in that evidence.

Nothing in the verdict above changes. The same r2
revision is re-baselined at the factual STATE high-water
2835: starts 2832-2835 preserved (all completed), N=6
(workflow default min(6, 10-4)), next iteration 2836,
review due after 2841 or earlier on acceptance/boundary.
The Journey close-out remains the first remaining start;
the AP reproduction/table bullet is done (2835) and the
remaining AP leg is the pre-registered experiment,
classification, and the conditional fix only on a bound
mechanism. The cycle does not close, no reporter runs,
and the disposition is `reviews/archive/RE-C624/revision-r1-to-r2-rebaselined.json`
(superseding the unapplied first disposition, which is
preserved on disk). The pre-rebaseline reports are
archived verbatim at
`reviews/archive/RE-C624/iteration-reports-before-rebaseline.md`;
the first-attempt r1 archives are preserved untouched.
