<!-- re-plan {"cycle_id":"RE-C057","revision":3,"status":"active","type":"ordinary fitted details-pane navigation","global_milestone":"G6","baseline_iteration":1230,"review_baseline":1233,"N":3,"latest_review":"reviews/review-RE-C057-r2.md"} -->

# RE-C057 — Ordinary navigation reaches changing fitted details

## Coherent outcome and accounting

A player in the ordinary fitted L1_3 viewer can navigate the existing scrollable
details pane, read its changing content, operate an exposed control, return to
that control and close/reopen it after content growth/shrink, pan and reflow.
Use real wheel/scrollbar input and the existing visible inventory preview control
as a dynamic-content consumer. This is independently useful PORT_ONLY presentation,
not C056's inventory-HUD integration, another inventory model or native UI parity.

C057r3/G6,N3,original baseline1230,review baseline1233. Preserve ALL THREE unique
starts1231–1233 and canonical COMPLETED milestone reports;3/10 consumed,seven
cycle starts remain,no unfinished IDs. First unused1234;review by1236 or a
standing early criterion. r1 used2/3;r2 used1/3. Both early achievement reviews
retain useful milestones without declaring original final acceptance complete.
No accounting reset. N budgets dependent milestones,not one assertion per start;
hard maximum10. No cycle close or closed-cycle reporter.

C056 CLOSED PARTIAL finalr3/G3,acceptance_met:false,project_complete:false.
All ten starts1221–1230 have canonical PARTIAL reports;no unfinished IDs;
intervals4+4+2,original baseline1220,final review1228/N2. No r4 or renamed
HUD-ablation/source/owner-lifecycle matrix. Its useful native-action and calculated
consumer positives remain,its unmet acceptance stays parked. This plan MUST NOT
be used to complete/relabel C056. C055/C054 completed and other parked verdicts
remain unchanged. Whole project incomplete.

## Evidence, dependencies and required reuse

- Immediate observed bottleneck:1230's six retained attempts failed before route
  completion. Attempt1 NameError,2 invisible control,3 status/canvas intersection,
  4 control-close failure,5/6 later post-pan status/canvas intersection. These are
  harness/visibility observations,not an established production regression.
  Evidence:evidence/product-iteration-1230.json and fresh attempt1–6 manifests.
- replay/input_play.py:986–1024 already owns the details canvas,scroll region,
  scrollbar,width binding and pointer-local MouseWheel handling. Reuse it;do not
  create a second scroll host or general navigation service.
- toggle_inventory:3434ff packs/unpacks labels;refresh_inventory_detail_controls:
  1443ff creates/removes live row controls;refresh/reflow can change geometry.
  Audit these actual producers/callers and existing pack_content behavior before
  deciding whether implementation is defective. If ordinary navigation already
  works,retain production and fix only the observing route;do not invent a bug.
- The existing visible Show/Hide inventory preview and current-owner812/1000
  provide sufficient real dynamic content. Existing packaged item selection may
  be used for812;no reward1019/native run/source admission research is needed.
  Separate ART SAMPLES/saved/SEF previews must remain honestly labelled.
- Existing original-mainloop,serial target HWND/PID input,foreground identity,
  before/after pins and teardown conventions are reusable. Take only necessary
  observing helpers,not the whole C054/C055 six-route matrix. Copy to fresh run
  paths,correct provenance,never execute a historical harness via --help.
- C0561229's read-boundary KeyError proves simulated refusal/recovery only.
  C0561230 has no after pins or scale2 result. C0551220 attempt2 artifacts were
  overwritten during1226 and are not intact acceptance inputs. Preserve history;
  no old-artifact restoration,repinning or missing-edge campaign.

## Dependent work and checkpoints

1. **Establish the ordinary consumer route and actual layout contract.**
   Audit content repack,scrollregion,visible extent and wheel/scrollbar targeting.
   At the current fitted scale,observe real input reaching an existing control,
   opening dynamic details,scrolling through the full relevant text/rows and
   returning to the exposed normal close control. Distinguish a wrong harness
   assumption from an unreachable consumer. Save clipped geometry and full-client
   images before changing anything. A control may legitimately be offscreen until
   scrolled to;simultaneous visibility of every label/control is not required.
2. **Fix only a demonstrated ordinary reachability defect,if present.**
   Repair existing layout/scroll/content caller code as needed so content is
   reachable after pack/unpack/reflow and pointer actions hit the intended widget.
   Preserve the complete fitted scene,existing primary pan/clock/Quit controls,
   normal wheel ownership and all labels. No hardcoded host pixel coordinates,
   hidden widget invocation,private yview forcing,automatic gameplay or UI clone.
   If implementation is already sound,make the observing recipe follow ordinary
   navigation instead of changing production to satisfy its incidental assertions.
   Combine audit,required fix and consumer smoke in a meaningful milestone.
3. **Join final both-scale navigation on one pinned revision.**
   In saved original Tk mainloops,serially exercise fitted scales1/2:
   scroll to the visible preview control;open;reach/read owner summary812/1000,
   the existing record control and its supported detail;return to the visible
   close control;close/reopen twice. Repeat after ordinary same-page pan and
   one real window resize/reflow plus restoration. Read content sequentially if
   it cannot fit simultaneously. Neither private state seeding nor a fresh
   dialogue/reward route is needed. Retain initial admitted page/delivery and
   verify pan/reflow/navigation do not mutate owner/RNG,script,quest/diary.
   Expected camera changes and normal calculated clock advancement are separate.

## Observable acceptance and verification

Completion requires actual ordinary BOTH-scale navigation of changing details,
not just yview values,winfo_viewable,a one-pixel rectangle intersection,nonempty
text properties or a scene-only screenshot. Capture whole-client/desktop images
that include the pane,show the actual summary/row/detail text across scroll
positions and show the entire targeted control within the clipped visible extent.
Guard its actual pointer location before every click;observe the intended state
transition. All relevant text must be reachable/readable over the sequence,not
merely any fragment of the enclosing label. Reach the scrollbar and exercise it
as well as the wheel;wheel over the scene must not scroll the details pane.

Content growth/shrink and reflow must leave a navigable scroll region:normal
scroll can return to the control after reading,closing,reopening and panning.
Record actual geometry rather than asserting the old fractional yview is a
semantic location. No arbitrary fixed-delay success,offscreen click,direct
command invocation or programmatic canvas scroll is consumer proof.

Observe access-only invariants of the live owner/items/RNG,script/quest/diary,
current page,presentation and active delivery. Keep the same admitted session;
do not freeze the clock or require immutable GameClock object identity. No
C056-specific HUD ablation,real-member intervention,unavailable-owner/old-HUD
callback matrix or full historical route is required or accepted as this outcome.

Pin the relevant production,harness and finite actual input population BEFORE
and AFTER execution,even on a failed run;integrity recording must not depend on
an unrelated six-route count. A failed run remains failed despite equal hashes.
Capture original foreground HWND/process identity before viewer/input,revalidate
immediately before restoration,record matching restored identity. Target-PID/HWND
guard every input;no overlapping UI routes. Normal visible Quit,original-mainloop
return,destroyed root,restored cursor/foreground,zero callback/harness errors.
Failed attempts remain immutable;new attempt paths and honest metadata required.

Default runs relevant existing suites if production changes and always exercises
the actual consumer. Permanent tests only for meaningful demonstrated behavior,
not copied wiring/text/defaults. After supported fix/proof,update replay/README.md
with ordinary navigation and PORT_ONLY limits. If no product change,record the
working route and observation correction without claiming a new game capability.
Optimization unmeasured unless an actual baseline/comparison is retained.

## r3 remaining route — freeze the final common observer

Independent review:reviews/review-RE-C057-r2.md.1233's attempt5/scale1 and
serial attempt7/scale2 support unanswered admitted initial page/delivery,
ordinary readable summary/row/detail,wheel/scrollbar,two close→reopen cycles
across before/after pan and actual HWND resize/reflow/restoration,access-only
state and clean visible Quit. Do not re-prove an alleged production bug.
Sequential whole-client summary/row/detail images cover the relevant text,
including the explanatory paragraph's ending. The owner label's max18px/1px
clips do not defeat the original sequential-visibility rule;do not demand
simultaneous whole-label visibility or accept a fractional-box guard alone.

Remaining original final-join gap:the executed observer pins differ.
attempt5/scale1:ce86a0a67048a90f5caa0fda4e53018af95af2b53e8757b0cc5c9965eca5bddc;
attempt7/scale2:b9ce1caab9814740cdd25372d7eb452ddde4be39fd23ffaf02e558392b2538d7.
All other74 source entries and16 archives agree;each run's pre/post pins match.
Only the current scale2 observer source remains in that run tree. Product1233's
scale2 includes_observer_sha256 incorrectly repeats ce86. Per-run positives are
valid,not a final same-observer joined matrix. No production regression is alleged.

1. Audit current observer and existing content/resize callers;freeze ONE final
   observer before serial fresh BOTH-scale runs. Record/retain its exact exercised
   source identity. No historical observer reconstruction,repinning or overwritten
   attempts. Correct product1233's scale2 hash explicitly under evidence ownership;
   leave1231–1233 canonical reports verbatim.
2. Repeat the supported r2 route unchanged:visible Start admits nonempty live
   initial Kotar page/active delivery WITHOUT reply. Ordinary wheel/scrollbar and
   exposed controls read summary,current-owner row and supported detail. Complete
   two explicit close→reopen cycles total,one before pan/reflow and one afterward.
   Retain initial page/delivery and modeled owner/script/quest/diary throughout.
   Real safe HWND shrink/refit/restoration,then ordinary post-restoration navigation;
   arbitrary undersized-window dialogue support is not required.
3. Join final scales SERIALly on the frozen production/harness revision;capture
   before/after finite input pins even on failure,whole-client sequential views,
   exact transitions and guarded visible Quit/mainloop/root/foreground/cursor/audio
   cleanup. If the observer changes after one scale's final run,do not use that
   run as same-revision acceptance. Repair local observing defects within this
   milestone;no one-iteration-per-arm quota or review-per-obstacle.

1233 scale1 attempts1–4 and scale2 attempts5/6 remain immutable FAILs;no visible
Quit on those routes. Attempt1 foreground restoration failed. Later route/cleanup
positives do not relabel them. All have unchanged before/after input pins.
Scale2 accepted7 restores a prepared taller normal geometry before maximizing,
not its original short remembered rectangle;scale1 transient normal geometry
extends below the desktop. Original maximized-fit restoration is supported.
Unknown native semantics and finite modeled RNG observation stay honest.
No new product behavior/native run or C056 matrix is required. Optimization
unmeasured. This is the SAME C057 outcome,not a successor campaign.

## Boundaries, ownership and review

No new inventory HUD/source/callback hunt,native layout,grant/equip/use/trade,
weight/capacity,actor admission,world/travel/save/combat work or renderer redesign.
Do not revive C039/C040/C045/C049/P382/C052/C053/C056 acceptance or repair historical
receipts. This bounded navigation outcome must stand independently.

Default owns implementation,evidence,STATE/sole NEXT and appended start/reports.
Strategist owns plans/review/archives/reset/transition;reporter owns RESULTS_RU.
This reviewer performs no implementation,RE,runtime,tests/builds,other agents,
application,staging or commit. LOOP stable;no policy change.

Review at3 new starts after1233/by1236,or early ONLY on achieved outcome,materially
invalidated route/scope,necessary protected-file change or repeated equivalent
failure without useful in-plan alternative. Local observing repairs and needed
source/caller changes remain default's work,not review-per-obstacle.
Resolve machine paths through automation.host_paths;guard every mutation under
project_root/outside protected roots. Native runtime changes only disposable/work
if a genuinely new supported necessity arises;none is required by this plan.
Common STOP/mode/single-primary/accounting/review/reporting gates apply;only operator
clears STOP. No new approval gate,driver,watcher,role mapping or UAC bypass.
UA-C023-ATTACH optional/dormant;UA-OMO-VERSION fulfilled;no user-only prerequisite.

## In-cycle revision handoff

Review:reviews/review-RE-C057-r2.md;decision:revise_approach,acceptance_met:false,
cycle_closed:false,project_complete:false. No C057 cycle close or reporter.
Verbatim r2 plan/reports archived BEFORE replacement under reviews/archive/RE-C057/;
revision2-closure.json preserves1231–1233,canonical body hashes and open-cycle status.
Recovery:reviews/transitions/RE-C057-r2-to-r3.pre-revision.json.
Ready REVISION receipt LAST:reviews/transitions/RE-C057-r2-to-r3.json.
REPORTS changes only its first machine header;all later bytes remain unchanged.

Default verifies actual bridge role/definition/success/usage/nonempty result and
real agent_id,then verify-revision,aligns factual STATE/sole NEXT at1233,applies
revise and checks status. No verify-transition/activate/reporting/reset.
First substantive1234 only after live shared gates;NEXT is the remaining SAME
C057 final common-observer both-scale admitted-page/before-after navigation route.
Prior C056 CLOSED PARTIAL and acknowledged reporting remain unchanged.

