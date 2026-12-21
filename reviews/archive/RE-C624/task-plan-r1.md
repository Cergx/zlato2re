<!-- re-plan {"cycle_id":"RE-C624","revision":1,"status":"active","type":"one uninterrupted calculated-Journey walk after a refused click + Diary continuity across travel + direct-click page closure (withdrawn production Journey panel, PORT_ONLY)","global_milestone":"G2","baseline_iteration":2831,"review_baseline":2831,"N":4,"latest_review":"reviews/review-RE-C623-r1.md","cycle_hard_max":10,"next_iteration":2832,"review_by_iteration":2836,"review_by_exclusive":true,"review_due_after_iteration":2835,"planned_game_sessions":0,"game_sessions_max":0} -->
# RE-C624 r1/G2 - Follow one Journey walk uninterrupted after a refused click, prove Diary continuity across travel and direct-click closure in the same run

[Review C623 r1](reviews/review-RE-C623-r1.md) · [C623 closure](reviews/archive/RE-C623/closure.json) · [C623 r1 final plan](reviews/archive/RE-C623/task-plan-r1.md) · [C623 r1 reports](reviews/archive/RE-C623/iteration-reports.md) · [C599 close review](reviews/review-RE-C599.md)

**RE-C623 closed PARTIAL (2829-2831 of 4 planned starts; the
fourth surrendered).** The pre-load timing route - the last
named discriminator on the G3 level leg - failed twice: 2829
attached before the load and bound the watch, but the in-game
reload was not delivered in the window; 2830 armed a 150 s
window, delivered the reload, and caught zero PUMPWRITE; 2831
refuted the object-recreation reading (one ECX, 66703336, across
every hit - a singleton), so the absent write is unexplained
between "the reload did not rebuild the watched list" and "no
load occurred". The firing control never fired, no writer was
captured, the conditional verified-equip leg was never
triggered, and the port is unchanged since 2800. Per the r1
close rule this leg ends as a boundary: no further slice without
a genuinely new evidence type named in the C623 review (a
statically identified appender anchor from a different structure
than the closed C620/C621 routes, or the never-run verified-equip
mutation route). G3 stays PARTIAL; this cycle is on the playable
spine instead.

On G2 the remaining named gap is a proof gap the C599 close
review recorded exactly: splitting controls across starts and
runs left the decisive sequence unobserved - no one route
follows the same walk after a refusal through a confirmed close
while comparing selectors, frame, step events, owners and Diary
from before travel; executing exactly once remains unproved;
the direct left-click route's page closure was not asserted.
Joining separate runs is not proof. This cycle closes those
three gaps in single production runs, fixing any defect they
reproduce.

## Outcome

One uninterrupted calculated-Journey walk in the withdrawn
production panel (PORT_ONLY, no native load): a refused click
mid-walk leaves the original walk executing exactly once to
arrival and confirmed page close; Diary rows are equal across
travel itself; the direct left-click route closes its page with
Go-no-invocation proven independently. Review is due after the
fourth start (2835) or earlier on acceptance; at that review
RE-C624 closes honestly (completed if the three gaps close with
no defect left open, partial if a reproduced defect or a harness
limit remains). Unused starts are surrendered at closure, not
transferred.

- **One continuous walk after a refused click.** Start the
  priest (or Kotar farewell) walk through the production panel's
  registered commands; while that SAME walk is in flight, issue
  a refused different-actor click and/or a premature command -
  without issuing a second Go - and follow the original timer
  chain through arrival and a confirmed page close. Assert:
  exactly one contiguous run of step execution (no duplicate or
  skipped step; the sampled after-token is retired exactly once
  and no replacement token is registered by the refusal); both
  selectors (exit and speaker), the map image and the walk owner
  unchanged by the refusal except for walk progress; Diary rows
  equal at every stage (next item). Extends the 2731/2732 test
  shapes (`tests/test_journey_actor_marker.py`
  `test_refused_click_preserves_the_scheduled_walk`,
  `test_live_timer_and_second_go`) without joining their runs.
  If the refusal, or a repeated Go, demonstrably replaces,
  duplicates or restarts the walk, that is the reproduced defect:
  fix it minimally in the movement/selector path in the same
  outcome and rerun the whole sequence; do not change
  left-click retargeting semantics beyond what the reproduction
  proves wrong.
- **Diary continuity across the whole route.** In the same run,
  sample the actual Diary rows before travel, mid-walk, at
  arrival, at page open and after close on the L1_3 -> L1_2 ->
  priest route, and assert the travel-unaffected rows are equal
  across travel itself (2732 sampled only from arrival onward).
  Sampled values only; no new Diary semantics are claimed.
- **Direct left-click route closure.** The Button-1-alone route
  (2733, `test_direct_left_click_route`) must assert the opened
  page actually closes: page 5224 offers only 568, invoking it
  dismisses the page (panel/page state sampled after), and
  Go-no-invocation is proven by an independent counter or journal
  (not a constant), with Diary rows equal at arrival, open and
  close.
- **Consumer acceptance.** All of the above through the
  production Journey panel at both supported window sizes
  (1280x720 and 1440x1040), windows withdrawn, no callback
  errors; afterwards the earned Kotar result (Inventory money
  x1000 / bracelet x1, dated Journal entry) still visible as in
  2728. If no defect is found, the cycle adds no gameplay: record
  that plainly - the deliverable is the closed proof gap on a
  working player action, or one minimal fix with its regression.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. This successor is offline by design (withdrawn Tk
   production panel); if the live mode at `begin` forbids even
   that surface, record the blocker and request review rather
   than substituting a weaker check. Runtime scope, if any
   native observation becomes necessary, derives afresh from
   AGENTS.md and the live STATE mode - it is not planned here.
2. Extend `tests/test_journey_actor_marker.py` (or the adjacent
   Journey harness it already uses) with the single continuous
   sequence above; run it at both sizes. One launcher, one run,
   samples at each action - no separate starts per field and no
   joining observations across runs.
3. On a reproduced defect: smallest fix in the owning
   selector/motion path, RED-before/GREEN-after evidence in the
   same start, adjacent Journey suites green (see Verification).
4. Request early review on acceptance (all three gaps closed in
   one run per size, defect fixed if any) or after the fourth
   start; unused starts are not spent once acceptance is reached.

## Verification and limits

Focused checks (the harness/test file and, only if the port
changes, the owning modules):
`python tests/test_journey_actor_marker.py`;
adjacent Journey/panel suites if the selector or motion path
changes (the gated real-Tk panel file only under its own
operator gate - a skip there is not coverage). Plus
`python tools/validate_evidence.py` and workflow status.

PORT_ONLY throughout: withdrawn-panel value-level sampling of the
calculated Journey, no native walking, no pixel capture, no
desktop input. The earned-state rows are the port's calculated
state, not a native save. G2 remains PARTIAL after this cycle in
every outcome: uninterrupted native-comparison walking, integrated
fresh start beyond the measured routes, and occupancy/native
comparison stay open; the G3 level leg stays closed as a boundary
per the C623 review; RL_24/P55/Diary (C8) and the retaliation
route stay parked; trigger time is not re-opened.

Withdraw root and children before updates. No runtime mutation is
planned; any staged artifacts only under `runs/<id>/`. No
authoritative or legacy writes, no visible-window work outside the
disposable game (none planned), no legacy access, no push, no game
data/PNGs/saves in commits. Protect unrelated changes.

## Accounting

Cycle baseline **2831** (RE-C623 closed at three starts; its
fourth planned start was surrendered, nothing transferred).
Review baseline **2831** (the factual STATE high-water at this
transition). N = **4**, shortened from the workflow default of 6
for a specific risk: the withdrawn production harness and the
three landed test shapes already exist, so the remaining work is
one continuous run plus at most one defect fix-and-rerun - four
starts bound that without manufacturing test-only revisions on a
working feature. First possible start **2832**; review due when
the fourth start above 2831 is consumed (2835) or earlier on
acceptance. At that review RE-C624 closes honestly; unused starts
are surrendered, not transferred to a successor.

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
