# RE-C048 r1 early review — retain the outcome, fit the actual display

## Verdict and executable owner decision

**REVISE_APPROACH in the SAME RE-C048; acceptance remains unmet.** Authorize a
bounded PORT_ONLY production display-fit correction for ordinary L1_3 at requested
`--scale 1` and `--scale 2`. Keep the native-backed single Journal action and
EVERY original consumer/state/ablation/provenance/exit requirement. Do not switch
to scale7, substitute fixtures, send offscreen input, or change the cycle ID.
This is not a C047 reopening or a new general layout/rendering campaign.

Accounting prerequisite was settled by DEFAULT during review:1159 is canonically
PARTIAL,STATE high-water1159 and no unfinished start remains. Selected report:
runs/iteration1159-journal-scale1-v3/iteration-report.md; factual evidence:
evidence/product-iteration-1159.json. No new RE,continuation or runtime acceptance
was authorized during review.
R1 spent one of four starts. R2 uses baseline1158, review_baseline1159, **N3**, first
unused1160, review by1162; preserve1159 and every attempt/report. This retains the
original four-start checkpoint rather than silently granting another four.
Cycle remains open at1/10, with no reporter or report reset.

## Current real behavior and decisive evidence

Read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md explicitly, plus live
STATE/NEXT, LOOP, plans, REPORTS, workflow status and selected production/diagnostic
paths. `python tools/re_workflow.py status` reports `review_pending`; the underlying
record has one start1159 and no finish at initial inspection. STATE was1158 and
NEXT still contained C048's zero-start activation snapshot. These stale summaries
cannot erase the durable start.
Before archive/replacement,default appended1159's canonical PARTIAL report and
aligned STATE high-water1159. Its canonical body hash is
216e61e98e1c4f2f12d9dc5f1a1b65b6bfb90d4810bc2efe4d15408bb06a60f6.
There is one settled partial start/report,no completed/failed/interrupted/
research-only or unfinished IDs. Its body and start marker remain verbatim.

Native identity is already independently supported, not a reason for another
runtime hunt: evidence/product-iteration-874.json records the screenshot-confirmed
`Журнал [J]` tooltip and actual Journal activation at source point902,648 in rect
(869,637,66,23), after closed Kotar dialogue. That record does NOT establish general
native input gates, native diary-row causality, native journal data execution or
pixel parity. Current replay/ui_panel.py guards the exact object5 contract;
replay/input_play.py has a single live opener, conservative closed-session/modal
checks and consumes a blocked Journal hit without falling through. These are
implemented behavior paths, NOT accepted visible pointer behavior.

The three retained diagnostic records are:
- runs/iteration1159-journal-scale1/acceptance.json
- runs/iteration1159-journal-scale1-v2/acceptance.json
- runs/iteration1159-journal-scale1-v3/acceptance.json

The first records label1924x910 versus an observer's incorrectly assumed1024x768.
The third records actual PhotoImage4176x3132 versus clipped label1924x910 on a
1920x1080 desktop. Both have empty `phases` and `pointer_events`, no callback error,
root destroyed and mainloop returned, but `clean_exit:false` and `quit_clicked:false`.
Their play_start/play_last images are rendered artifacts, not completed desktop
acceptance phases. No input/Journal/ablation/ordinary Quit acceptance was achieved.
The request's scale2 dimensions2088x1566 and target near1839,1321 are a calculated
projection, not a second observed Tk acceptance run. At scale1 the source-point
projection is near3679,2642, also outside this desktop.

Production explains the mismatch: non-RL_5 frame dimensions derive from the whole
scene divided by scale; crop_viewport preserves those frame dimensions, and
_overlay_static_hud resizes the1024x768 HUD to that frame. Merely mapping through
the clipped label is not a correct image transform. Three observer geometry
repairs expose one production presentation dependency, not three RE starts or
three independent native failures. The reported targeted tests are not consumer
proof and were not rerun by this reviewer.

## Bounded supported route for default

1. Implement the fit in ordinary production L1_3, not in the scratch observer.
   Reuse C047's controls/details separation where needed: retain ordinary reply,
   Journal, pan, provenance/status and Quit controls; wrap/scroll secondary details
   with ordinary visible controls instead of hiding/deleting them. Do not shrink,
   reframe or regress the accepted RL_5 scene/control path.
2. Use a shared scale1 display-fit reference, bounded initially by1024x768 AND the
   measured remaining client area after readable controls, borders and work-area
   insets. Uniformly fit the existing world-view content; do not introduce another
   crop, change camera/world/state or replace its pan semantics. Scale2 displays
   half that reference on each axis (integer rounding allowed), NOT another fit
   that enlarges scale2 back to the scale1 size. Re-evaluate the available area for
   dialogue/closed/Journal phases; a stable conservative fit across those phases
   is sufficient. No monitor-resolution/DPI/system-policy change is needed.
3. Compose readable screen-space dialogue/HUD into the fitted presentation using
   their actual output geometry. Preserve existing source/scene/camera semantics
   and all affected refresh/scene-switch/input callers. Hit testing must share the
   final image transform, explicit origin/letterboxing and any widget border, not
   use a clipped label's width as a substitute. Preserve the resource guard,
   conservative session/modal gates and no-click-through. This is bounded caller
   integration, not a new generic GUI framework or a native1024x768 camera claim.
4. Record requested scale, pre-fit frame, reference/final image dimensions, fit
   factor, work/client/image rectangles, actual pointer position and mapped source
   rect. Show the full final image and accessible ordinary controls on this host;
   show that scale2 really has half the scale1 fitted reference dimensions. Existing
   world content/provenance must survive; fit is explicitly PORT_ONLY. Unit tests
   of geometry alone do not satisfy this gate.
5. On one final pinned relevant production/input revision, execute the original
   real-Tk ordinary L1_3 matrix at BOTH requested scales: initially empty Journal,
   actual admitted Kotar farewell controls, dated road title/date/description,
   close/reopen/state preservation, ordinary pan and screen-space hit invariance,
   dispatch-only ablation/no mutation, ordinary alternative Journal button,
   restored same-hit retry, visible pointer Quit and clean mainloop/root teardown.
   Use fresh distinct artifact paths. The observer may inspect live state and
   observe the real mainloop; it may not repack production widgets, inject state,
   invoke callbacks/buttons as input or manufacture source restoration.

Production display fitting is newly authorized; consumer acceptance is NOT
weakened or replaced. The prior phrase "both realized scales" now means measured
fitted scale1 geometry and its genuine half-size scale2, not the impossible raw
4176x3132/2088x1566 desktop surfaces. Source rendering scale and additional fit
must be reported separately. No claim of unmodified physical source-pixel scale.
Default may repair local harness/layout problems and follow required callers
within this boundary without a review per phase. Review again only on the standing
early criteria or interval limit; no need to spend all three remaining starts.

## Integration, operational cost and user actions

Existing calculated farewell/owner/item/quest/journal consumers remain the target;
no complete HUD subsystem, new native game run or new diary-provider hunt is
required by this decision. Captured/admitted world inputs and PORT_ONLY camera,
layout and diary remain explicit; natural admission/general VM/native diary
parity and all parked outcomes remain unsupported/unchanged.

The demonstrated bottleneck is a clipped actual image, not an unavailable user
or broken Journal source identity. Scale7-only acceptance would evade the named
scales; simply weakening the observer would click different pixels. A final-frame
transform with preserved scale relation is the bounded corrective dependency.
Comparative optimization is **unmeasured**: no baseline speedup, allocation or
render-time claim is made. Avoid general renderer optimization work.

No user-only blocker or new approval gate. UA-C023-ATTACH remains optional/dormant;
UA-OMO-VERSION fulfilled. USER_ACTIONS stays short and Russian. STOP, runtime mode,
sole-primary ownership, protected inputs and operator-owned role mappings stand.

## Delivery and default-owned application

Archive verbatim r1 plan and completed pre-r2 REPORTS before replacement, including
1159's canonical PARTIAL body; record hashes, cycle_closed:false and recovery
inputs. Preserve active report markers/bodies verbatim; metadata only changes.
Ready revision receipt is written LAST:
reviews/transitions/RE-C048-r1-to-r2.json.
Archive/disposition: reviews/archive/RE-C048/.
Recovery: reviews/transitions/RE-C048-r1-to-r2.pre-revision.json.
No closed-cycle reporter inputs exist or are required for this revision.

Parent independently verifies actual specialist bridge role/definition/success/
usage/nonempty result, records its real bridge run ID in pending workflow status,
then runs verify-revision, aligns STATE/sole NEXT and applies revise/status. Do
not claim execution from this review's role label or receipt alone. Do not use
activate/verify-transition, reset REPORTS, repeat C047 reporting or dispatch another
review for the same completed decision.

STATE recommendation: keep1159 PARTIAL and original diagnostics/test results with
no accepted physical input; set sole NEXT to C048r2/G6,N3,baseline1158,review1159,
new0/3,cycle1/10,next1160,reviewby1162; implement the bounded production fit and then
run ALL unchanged Journal consumer gates at measured fitted scales1/2. Keep
pending/ready/unapplied versus verified/applied distinct. Older partial closures
and1156/1122 interrupted accounting remain untouched. No whole-project completion.

Reviewer edits only owner plans/metadata/review/archive/receipt files. No STATE,
implementation, tests or evidence edits; no runtime, GUI acceptance, RE start,
continuation, agents, staging or commit. Selective reads and file/accounting hashes
verify owner delivery; parent owns workflow verification/application and subsequent
implementation checks.
