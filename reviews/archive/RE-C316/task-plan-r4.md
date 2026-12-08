<!-- re-plan {"cycle_id":"RE-C316","revision":4,"status":"active","type":"Calculated Journey ground-retarget initial timer recovery","global_milestone":"G2","baseline_iteration":2185,"review_baseline":2188,"N":2,"latest_review":"reviews/review-RE-C316-r3.md"} -->

# RE-C316 r4 — Keep A installed until B's timer and frame are ready

## Outcome and accounting

On a live positive-step ground route A, if the ordinary replacement click B
cannot register its initial timer or prepare its first frame, keep A's live
receiver, goals, photo, and scheduled route intact. The same B click must
still work. R3 registers before preparing B's frame but places B's STAGING
token and both goal projections on the live receiver *before* registration;
it restores A on refusal. This is the same C316 transaction, not C309 re-arm,
C303 exit publication, C315 Take recovery or a new scheduling framework.

Cycle baseline 2185; review baseline 2188; N2, first 2189, review by 2190
before 2191. All three completed starts/reports 2186–2188 are retained
(cycle 3/10); failed/interrupted starts also count. Review early only on
achievement, material route invalidation, necessary protected writes or
equivalent failures with no useful alternative. N is not a quota.

## Intended consumer acceptance

1. Keep `acba1139…` as the matched pre-r1 A/B split. On the same held `l1_2`
   schema16 Priest route use footprint-valid exposed ground A/B outside
   actor/exit hits, with A advanced and its timer live. Capture the mixed
   B receiver/goals + A photo in the reached r3 registration hook as the
   control for this repair. The historical inside-old-registration and
   reached r1 two-fault observations are still unacquired; neither final
   zero compose nor the r3 control establishes them. Do not rerun older
   revisions solely for those archive gaps or silently promote that criterion.
2. In the fixed build, one restored-before-raise registration refusal
   observes A *in* the hook and again at synchronous handler return, before
   pumping. Compare active motion identity, scene/Player, XY/index, both goal
   projections, installed Tk photo identity/full RGBA hash and fixed A/B
   patches, and A's live Tcl ID/info. No B publication, candidate timer,
   recovery compose/photo swap or escaped callback; A advances on its own
   registration. For a reached photo-preparation refusal after B registration,
   pin B's candidate ID/info and observe A still installed at the failure;
   assert only B's registration is removed at synchronous return and no
   candidate callback moves either route. Target preparation without making
   the fault depend on B being installed in a live goal slot.
3. Retry identical B in the same panel without Stop, Restart or Load. Sample
   A's actual live registration *after* the last gating pump and before
   delivery; inspect its retirement before any subsequent pump. B starts
   from presented A XY and its visible goal replaces A. Follow token-bound
   callback/step events through A's former due bound (from actual registration
   and delay, with real timer execution positive control), then require one
   replacement route, contiguous steps, exact cell `[319,64]` / `[3834,583]`,
   and the ordinary Priest marker/offer 5224→568. Retain checked owner,
   overrides, ordered requests, diary/rows and bracelet 1019×1; no claim that
   one route is one step. Preserve zero-step, actor/exit and travel semantics.

## Dependent work and boundaries

Reuse the existing ground planner, held route, C291 timer observations and the
current C316 test. Make a focused r3 boundary control and the local fix in the
same iteration when feasible. Keep the B token and candidate goal local through
registration and fallible frame preparation; pass the prospective ground goal
as renderer input rather than borrowing a live goal slot. Commit at the
prepared publication boundary. If preparing after registration, cancel only
B on preparation refusal; do not repaint A as recovery. Bind B's initial
callback to its token so it cannot advance whichever motion happens to be
current before commit or after retirement. Retire A only on successful B
commit. No generalized rollback, scheduler, planner or shared harness rewrite.

PORT_ONLY. Before Tk root creation/focus verify live owner/STOP/control and
operator idle. After focus and immediately before each delivery/capture,
verify exact Win32 foreground window/PID and unchanged last-input tick; abort
on mismatch/new input. Use existing input-gate primitives, not unconditional
focus in `_choose_exit`/`_choose_actor`. Generated Tk is not physical input.
While attended, stay background-safe; a skip is not consumer acceptance.
No new native/captured claim, proof-only old runs, full suite or protected writes.

No user prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Default verifies specialist execution and the ready revision, aligns factual
STATE and applies `verify-revision`/`revise` before durable begin 2189. STOP,
mode, owner, roles and LOOP unchanged; no activation, report reset or reporter.
