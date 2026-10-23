<!-- re-plan {"cycle_id":"RE-C047","revision":2,"status":"active","type":"PORT_ONLY ordinary RL_5 viewer layout and pointer accessibility","global_milestone":"G6","baseline_iteration":1156,"review_baseline":1157,"N":3,"latest_review":"reviews/review-RE-C047-r1.md"} -->

# RE-C047 — Usable full-scene RL_5 controls on the ordinary desktop

## Coherent outcome and accounting

The ordinary production `python -m replay.input_play --play --scale 1 rl_5`
and scale2 viewer must show its full 1024×768/512×384 scene and let a user
read current status, reach existing controls and Quit with the pointer inside
the desktop work area. Long notices and dynamically shown read-only information
must remain accessible without pushing exit or command controls off-screen.
This is explicitly PORT_ONLY usability, not native UI parity.

C047r2/G6,N3,original baseline1156,review1157,new0/3,cycle1/10,
firstunused1158,reviewby1160 or standing early criteria. Preserve the one
completed start/report1157 and all attempts;no failed/interrupted/unfinished IDs.
N is a maximum,not a quota;dependent repairs and acceptance may share one start.
C046 reporter was acknowledged before1157;do not repeat it for this revision.

C046 CLOSED PARTIAL finalr3/G2,1147–1156=10/10: nine PARTIAL and1156
INTERRUPTED,no unfinished/failed IDs;intervals4+3+3. Original active-command
acceptance remains false. Native direct retarget,both-scale replacement/
refusal/continuity/retry,post-pan continuation and separate connection-only
restoration/arrival are supported.1156 observed scale1 missing-file refusal
before Tk and same-path byte restoration,not ordinary retry,scale2 recovery,
final joined matrix or completed native-input assessment. All ten starts and
canonical reports are archived verbatim. No r4 or renamed replacement/loader/
final-matrix campaign. This successor cannot retroactively complete C046.

## Demonstrated problem and distinct boundary

The retained1155 scale1 desktop image clips lower UI at the taskbar; result
root bounds[20,43,1154,1104] exceed a1920×1080 desktop while the scene remains
1024×768.1152/1153 needed harness-side status/scene rearrangement. Ordinary Quit
callbacks completed,but scale1 pointer visibility/access was never established.
Production `input_play.py` stacks full scene,long notices,status and many
controls vertically,with Quit packed last. Fix that ordinary surface,not its
observer. Do not claim a reproduced new-code pass from historical captures.

No movement/route/input-contract extension,native capture,physics change,
natural actor admission,native UI reconstruction,C044 crossing,C045 removal,
C042 checkpoint,C039 aggregate,C040 attributes,C029 appearance or audio work.
No required-file ablation/recovery matrix or active replacement acceptance in
this task. A settled supported command and one occupied refusal are sufficient
to observe layout/state/input continuity;they do not reopen C046.

## Required reuse and implementation boundary

- `replay/input_play.py`: root/scene label,viewport_controls,pan/follow buttons,
  viewport_status_label,presentation notices,session Hero read-only toggle,
  dynamically packed choice/detail frames and `quit_viewer`. Read all affected
  pack/refresh/close callers before changing widget parenting or layout.
- Existing Tk frames/scrollbars in this module establish the toolkit convention.
  Prefer a bounded control/status pane or ordinary scrolling over a new UI
  framework. The exact boring layout is default's decision after reproduction.
  Keep full scene size and complete provenance/unsupported notices accessible.
  Do not create a duplicate viewer or delete functionality to make it fit.
- Preserve existing ground label bindings and widget-local coordinate transforms,
  scene composition,viewport camera,scheduled ticks and mover/session identity.
  Screen relocation must not become a world/camera offset. Shared L1_3 callers
  must still display their ordinary controls if the common root layout changes.
- Retained1153/1155 desktop/state observers and existing Tk capture/input helpers
  may be reused selectively. Do not inherit unrelated phases as requirements or
  treat a109KB multi-campaign harness as production code. No framework rewrite.
- `replay/README.md`: document changed ordinary layout and access/scroll behavior,
  with PORT_ONLY labelling and no native/gameplay upgrades. Follow existing tests
  only for real consumer-visible boundary defects;no widget-name/source-text tests.
- Resolve project/input roots through `automation.host_paths`;guard every write.
  Outputs under `runs/`;authoritative/legacy inputs immutable. Native runtime
  is unnecessary and must not be launched for this UI-only task.

## Dependent work and acceptance

1. **Reproduce the ordinary surface and choose a bounded production repair.**
   Record actual desktop WORK AREA (not only total display),window/client bounds,
   realized scene size,and the status/control/Quit clipping or reachability.
   Launch through the ordinary CLI;the observer must not rearrange,hide,reparent,
   resize individual widgets,replace the mainloop or invoke private callbacks
   to simulate a usable layout. Keep the existing scenario admission/identity.
   Implement the minimal common-layout repair and preserve readable disclaimers.
2. **Exercise actual controls and correct command coordinates.**
   At scales1/2,ordinary pointer input must reach pan/follow and the saved Hero
   read-only toggle as applicable. Show/hide that dynamic content,make the status
   and its longer unsupported-target text accessible,and return to a full scene.
   If scrolling is needed,use its real visible controls/wheel path,not direct
   yview mutation. A supported settled ground click after pan must resolve from
   the current camera/widget-local coordinates and reach its expected cell.
   One occupied-cell refusal must be readable and preserve the settled mover
   and accepted destination at the synchronous command boundary. No active
   retarget,exact native timing or expanded navigation claim.
3. **Prove ordinary usability on one final production revision.**
   Both scales use one pinned module/input revision,distinct artifacts,real Tk
   mainloop and actual desktop captures with scene/status/control geometry.
   Show full scene dimensions;pointer reachability is not `winfo_ismapped`,
   a Button.invoke call or an event sent to off-screen coordinates. Observe the
   changed UI and movement result,then click the visible Quit control through
   the ordinary pointer path and verify clean exit/no callback exception.
   Reproduce clipping on retained pre-fix code or preserve the fresh baseline
   run;show corrected surface on the same desktop work area. No source-text
   ablation is needed for a visually reproduced layout defect. If shared
   L1_3 layout changes,smoke its ordinary initial dialogue/visible reply/Quit
   without reopening branch or checkpoint acceptance.

Completed means the ordinary CLI surface,not a harness-repacked surface,is usable
at both realized scales on the measured desktop work area. Scene pixels stay at
their requested size;status/provenance and existing controls remain accessible;
layout changes preserve correct current-camera ground input and live state;
visible ordinary pointer Quit exits cleanly. Supported calculated movement,
captured/admitted inputs and PORT_ONLY UI remain separately labelled.

If the full scene cannot physically fit a smaller work area,do not silently
shrink it or assert universal desktop support. Name the measured limit and
provide ordinary access/scrolling while retaining scene dimensions. This plan
requires proof on the configured host's measured work area,not every resolution.
No performance claim without a comparison;geometry/reachability is the outcome.

## r1 review correction — same outcome, not another cycle

Iteration1157 delivered ordinary full-scene layout,actual wheel/Hero show-hide,
pan,current-camera settled arrival,readable occupied refusal/state continuity
and pointer Quit at both scales,plus L1_3 initial/reply-center/Quit smoke.
The early independent review preserves these observations and the completed
canonical report,but does not close the cycle:the production layout diff
removed the existing spell-preview button's text,leaving a blank control.
Original acceptance above is unchanged;existing controls must stay identifiable.

Restore `Preview BoilingBlood effect frames (PORT_ONLY)` on the existing
spell_button,using its existing callback. Inspect touched pack/refresh callers
for comparable lost labels without broad refactoring. Prove this control with
one ordinary pointer open/close of its existing preview;no spell mechanics RE.
Then exercise the original both-scale ordinary acceptance on the corrected
production revision,plus the shared L1_3 initial/reply-center/Quit smoke.

Record production/readme and actual selected input identities before/after
those final runs. Keep distinct new artifact names;do not overwrite1157 images.
Retain process output/normal return,callback/failsafe state and post-mainloop
Quit observation in durable final results. Do not claim quit_release_seen was
in the1157 saved JSONs:that event is later in the retained observer.

baseline-scale1.json and the PNG now at its named desktop path have different
digests;the PNG matches the newer evidence ledger and still visibly clips details.
Describe those as separate observations,not one exact geometry/image pair.
Preserve raw inputs and the1157 report;an attributed correction can clarify
the evidence without rewriting history. No native launch or baseline rerun is
required merely to fix that association. No exhaustive import/filesystem audit.

## Review, continuation and boundaries

Review by1160 after three starts above1157,or early only on achieved outcome,
materially invalidated route/scope,necessary protected-file change,or repeated
equivalent failures with no useful in-plan alternative. Local Tk/query/capture
issues are repairable in-plan;do not review after every helper or manufacture
three starts. Every failed/interrupted start counts;cycle hard max remains10.

Before each start reread live STATE/sole NEXT,plan/status and STOP/primary gates.
Use only the operator-selected existing OMP /loop or isolated official OpenCode
/ralph-loop. No second primary,new driver,scheduler,watcher or model-role change.
Only operator clears STOP;continue does not clear pause/STOP. Prior native
stop/exit,requests/children and owner/session/process facts are required before
handoff. This bounded specialist is not a primary and starts no RE.

Latest review:`reviews/review-RE-C047-r1.md`,decision revise_approach.
Verbatim r1 archives/disposition:`reviews/archive/RE-C047/`.
Recovery:`reviews/transitions/RE-C047-r1-to-r2.pre-revision.json`.
Ready REVISION receipt LAST:`reviews/transitions/RE-C047-r1-to-r2.json`.
Parent verifies bridge role/definition/execution/actual usage/result and hashes,
runs verify-revision,aligns factual STATE/sole NEXT,then revise/status.
No closed-cycle activation,REPORTS reset,successor cycle or reporter.
Historical C046 close/reporting stays acknowledged;original outcome remains partial.
UA-C023-ATTACH optional/dormant;UA-OMO-VERSION fulfilled;no user-only blocker.
Whole project incomplete. Reviewer leaves STATE,LOOP,status,RESULTS_RU,evidence
and implementation untouched;no runtime/tests/builds/agents/staging/commit.
