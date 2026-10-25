# RE-C057 r1 review — revise the observing approach, keep cycle open

## Decision and accounting

**revise_approach; acceptance_met:false; cycle_closed:false; project_complete:false.**
Keep the SAME ordinary fitted details-pane navigation outcome and cycle ID.
C057 has exactly two starts,1231/1232,each canonically COMPLETED as a milestone;
no unfinished,failed,partial or interrupted iteration IDs. Original baseline1230;
r1 review baseline1230/N3 used2/3. Early review was requested on reported achievement,
which is not fully supported by the retained evidence. Do not rewrite those reports.
Authorize r2/G6,N3,review baseline1232,next1233,review by1235;2/10 cycle starts
remain consumed,eight remain available. N is a maximum,not a three-step quota.
No cycle close,successor cycle,report reset or closed-cycle reporter.

## Independently supported behavior

Inspected the active r1 plan,1231/1232 canonical reports,baseline C056 final review,
product evidence,accepted1232 manifests and observer,focused production resize code,
and full-client summary/detail images. Accepted paths are:

- `runs/iteration1232-c057-pan-reflow/attempt13/scale1/run.json`
- `runs/iteration1232-c057-pan-reflow/attempt14/scale2/run.json`

Both manifests have PASS,zero errors,real same-page viewport pan (418,313→434,313;
209,157→225,157),actual HWND SetWindowPos resize and normal/maximized restoration.
Observed smaller fitted images are886×665 and187×140;restored images1024×768 and
512×384. The existing production `<Configure>` path at input_play.py:2555–2580
is debounced,display_fit_mode-gated and uses refresh(request_focus=False).
This is a supported PORT_ONLY resize fix,not merely a harness correction.

Real wheel and scrollbar-thumb input move the pane;scene-wheel control leaves it
unchanged. Whole-client owner-summary and selected-detail images show readable
1000-money/one-record/reference812/amount1000 and the exact current-owner row plus
supported no-description detail. The control is exposed before each open/close;
content grows/shrinks. One reopen and a final close are observed per accepted route.
Normal visible Quit,original mainloop return,root destruction,pre-run foreground
identity revalidation/restoration,cursor restoration and zero errors are retained.
All manifest-referenced screenshot hashes were independently checked. Before/after
pin files are byte-identical for each route,with16 configured archives and68 source
files;accepted observer hashes match. Equal access snapshots cover modeled owner,
script,quest/diary and presentation state,with expected camera/clock differences
handled separately. `rng_state_retained_in_viewer:false` is not a sampled RNG state;
do not describe it as byte-equal live RNG evidence.

The evidence records536 existing tests passed;reviewer did not rerun tests.
No native game/DXWnd was launched by these runs. Captured/admitted/calculated owner
semantics,preview labels and unsupported item actions remain unchanged. This does
not reopen C056's parked HUD causal/source/owner-lifecycle acceptance or upgrade
any other partial cycle.

## Original acceptance not yet demonstrated

1. **Non-vacuous initial-page/delivery preservation.** Archived r1 dependent step3
   explicitly requires retaining the initial admitted page/delivery and observing
   current page,presentation and active delivery. In BOTH accepted manifests,
   `access_baseline.dialogue` has index/page_kind/page/delivery/content=`None`,
   presentation_closed=true and no presentation IDs. No click starts admitted
   Kotar. The observer's after_scene proceeds directly to start_pan_and_reflow;
   access_after_pan/after_navigation merely preserve the absent page. Full-client
   screenshots independently show no active dialogue. Empty-equals-empty does not
   satisfy that named requirement;this is an observing-route omission,not evidence
   of a production regression.
2. **Two actual close/reopen cycles and joined before/after navigation.** Each
   accepted manifest's pointer sequence is open→select→close→reopen→final-close,
   then Quit:one reopen,not the r1 step3's two close/reopen cycles. Pan and resize
   restoration precede its first preview open,so that route is post-pan/reflow
   only.1231 provides useful earlier scale1 baseline,not the final both-scale
   before/after sequence on the resized production revision. Do not count initial
   open as reopen or a scrollbar action as a content lifecycle transition.

Attempt13/scale2 remains FAIL:concurrent GUI routes caused the foreground gate to
refuse before input;events=[],pins unchanged,mainloop/root cleaned,but cursor and
foreground restoration did not verify. It provides no acceptance credit. Serial
attempt14/scale2 is a genuine positive,not an erasure of that failure. All earlier
failed attempts remain immutable;their detailed taxonomy is not necessary here.

## Executable remaining route — same outcome, no new subsystem

Use the existing explicit Start admitted Kotar control to establish the unchanged
initial page and active delivery WITHOUT choosing a reply. Record a nonempty live
page/delivery/presentation baseline. In the same session at each fitted scale,
use real ordinary wheel/scrollbar/visible controls to read the dynamic details and
complete two close→reopen cycles. Demonstrate navigation before pan/reflow and
again after ordinary pan,actual HWND resize and restoration,retaining that initial
page/delivery and owner/script/quest/diary state. Capture full-client sequential
text/control views and transitions,not merely properties or partial intersections.
Audit the actual page/resize/content callers first;fix production only if this
route demonstrates a defect. No reward branch,new inventory model,native run,
C056 ablation/source/lifecycle matrix or copied historical six-route harness.

Retain real target HWND/PID and foreground identity guards,serial GUI execution,
before/after finite input pins even on failure,original mainloop and visible Quit.
Reuse the present observer narrowly in fresh immutable paths;do not build another
navigation service or weaken guards. No arbitrary delay-only success. Read actual
clock values without requiring clock object identity/frozen active time. Report
unavailable RNG internals honestly rather than manufacturing a state snapshot.

The operational bottleneck is incomplete acceptance composition and,once again,
overlapping GUI routes. Two accepted routes show the product is usable;do not
turn this into generic harness optimization or another long native-source hunt.
Optimization remains unmeasured. Optional user help is unnecessary;UA-C023-ATTACH
stays dormant and UA-OMO-VERSION fulfilled. Stable LOOP/safety/roles remain unchanged.

## Preservation and handoff

Verbatim pre-edit inputs:`reviews/archive/RE-C057/task-plan-r1.md` and
`iteration-reports-through-r1.md`;disposition:`revision1-closure.json` explicitly
records cycle_closed:false. Ready REVISION receipt last:
`reviews/transitions/RE-C057-r1-to-r2.json`. No reporter-input path is produced.
Only REPORTS' machine header changes;all subsequent bytes and canonical bodies
stay verbatim,including the1232 claim qualified by this review.

Default independently verifies the actual bridge role/definition/success/usage/
nonempty result and real agent_id,then verify-revision,aligns factual STATE/sole
NEXT and applies revise. Do not use activate/verify-transition or dispatch reporter.
Recommended STATE alignment:retain high-water1232 and both completed milestones;
state C057 acceptance remains OPEN for the nonempty initial-page continuity and
repeated joined before/after route above. Preserve the useful resize/navigation
positive and failed overlap attempt. NEXT becomes that same C057r2 route after
revision gates;first1233 only under live STOP/mode/single-primary/accounting gates.
Whole project remains incomplete. Reviewer edits no STATE/status/implementation/
evidence/RESULTS_RU,starts no RE/runtime/tests/builds/agents,stages/commits nothing.
