<!-- re-plan {"cycle_id":"RE-C316","revision":5,"status":"active","type":"Calculated Journey ground-retarget initial timer recovery","global_milestone":"G2","baseline_iteration":2185,"review_baseline":2189,"N":2,"latest_review":"reviews/review-RE-C316-r4.md"} -->

# RE-C316 r5 — Isolate scheduled ticks during ground retarget

## Outcome and accounting

On the held positive-step ground A→B click, A remains installed and usable
when B cannot register its initial timer or prepare its frame. The same B
click then retires A, runs only its own route and permits offered Priest play.
R4 fixes the r3 installation order, but the shared tick still resolves the
current motion instead of rejecting a dispatch from a different token.
This is the same C316 transaction, not C309 re-arm behavior or a new scheduler.

Cycle baseline 2185; review baseline 2189; N2, first 2190, review by 2191
before 2192. Preserve four completed starts/reports 2186–2189, including
late begin 2189 (cycle 4/10); failed/interrupted starts count. N is a maximum:
review early only on achieved outcome, material route invalidation, necessary
protected writes or equivalent failures without a useful in-plan alternative.

## Intended consumer acceptance

1. Retain `acba1139…`, `fb7a7804…` and `cd42deab…` as the matched historical
   split, r3 mixed registration and r4 observed recovery, respectively.
   Preserve the earlier missing boundaries without old-revision replays.
   Use the same held calculated `l1_2` schema16 Priest route and positive-step
   footprint-valid A/B outside actor/exit hits. Demonstrate the wrong-token
   defect against r4 or an unbound mutant using the captured candidate
   callback against MOVING A, or A's stale callback against MOVING B.
   Require a live MOVING mismatch and an index/position or
   live-callback change to discriminate the control. Label deliberate
   dispatch separately from ordinary Tcl delivery; do not infer a natural
   race from the control. Fixed foreign dispatch must leave the other
   route's XY/index/events/registration unchanged; current-token callbacks
   have a real execution positive control.
2. Keep A installed while registering B and preparing the candidate
   frame. At the reached registration refusal and synchronous return,
   compare active motion, scene/Player, XY/index, both goal projections,
   installed Tk photo identity/full RGBA and fixed A/B patches, and A's Tcl
   ID/info. Observe no candidate compose/registration or recovery repaint
   and no escaped callback; A advances on its own registration. Count
   candidate preparation independently of the live goal slot. At the
   reached photo-preparation refusal observe A still installed and name
   B's actual candidate Tcl ID/info; only that ID is removed at synchronous
   return. No Stop, Restart, Load or receiver substitution for recovery.
3. Retry the identical B click in the same panel. Sample A's then-live ID
   after the last gating pump; invoke synchronously and inspect retirement
   before another pump. B starts from presented A XY and its visible goal
   replaces A. Record token-bound callback/step events through A's former
   due bound from actual registration and delay; no A dispatch in the
   ordinary retry, one B route, contiguous steps and exact cell `[319,64]`
   / `[3834,583]`. Play ordinary Priest marker/offer 5224→568 and retain
   checked owner, overrides, ordered requests, diary/rows and bracelet
   1019×1. One route is not one step. Preserve zero-step, actor/exit and
   travel behavior and C309's existing refusal semantics.

## Dependent work and boundaries

Reuse the existing C316 Tk case and C291's live timer observations.
Bind the shared tick to the scheduling motion at each surviving registration
and reject non-current or non-MOVING tokens before touching state. Preserve
r4's timer-before-frame order, local goal override and cancellation boundary;
remove the now-unreachable legacy positive-ground registration branch.
Do the discriminating control, local repair and intended consumer check as
one milestone when feasible. Use another start only for a concrete
remaining in-scope problem; no further proof-only revision.

PORT_ONLY. Verify live owner/STOP/control and operator idle before Tk root
creation/focus. After focus and immediately before each delivery/capture,
verify exact Win32 foreground window/PID and unchanged last-input tick;
abort on mismatch/new input using existing gate primitives. Generated Tk
is not physical input. While attended stay background-safe; a skip does
not establish consumer acceptance. No native/captured claim, full suite,
protected writes, generalized rollback or scheduler rewrite.

No user prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Default verifies specialist execution and the ready revision, aligns factual
STATE and applies `verify-revision`/`revise` before durable begin 2190. STOP,
mode, owner, roles and LOOP unchanged; no activation, report reset or reporter.
