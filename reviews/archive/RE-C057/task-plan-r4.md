<!-- re-plan {"cycle_id":"RE-C057","revision":4,"status":"active","type":"ordinary fitted details-pane navigation","global_milestone":"G6","baseline_iteration":1230,"review_baseline":1234,"N":3,"latest_review":"reviews/review-RE-C057-r3.md"} -->

# RE-C057 — Ordinary navigation reaches changing fitted details

## Coherent outcome and accounting

A player in the ordinary fitted L1_3 viewer can navigate the existing scrollable
details pane, read its changing content, operate an exposed control, return to
that control and close/reopen it after content growth/shrink, pan and reflow.
Use real wheel/scrollbar input and the existing visible inventory preview control
as a dynamic-content consumer. This is independently useful PORT_ONLY presentation,
not C056's inventory-HUD integration, another inventory model or native UI parity.

C057r4/G6,N3,original baseline1230,review baseline1234. Preserve ALL FOUR unique
starts1231–1234 and canonical COMPLETED milestone reports;4/10 consumed,six
cycle starts remain,no unfinished IDs. First unused1235;review by1237 or a
standing early criterion. r1 used2/3;r2 used1/3;r3 used1/3. Earlier milestones
and their original reports remain useful,not full-cycle acceptance declarations.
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

## r4 remaining route — pre-viewer process identity on the final common observer

Independent review:reviews/review-RE-C057-r3.md.1234 closes r2's mismatched-observer
gap:the exact retained observer SHA256 is
b9ce1caab9814740cdd25372d7eb452ddde4be39fd23ffaf02e558392b2538d7
at BOTH serial scales;16 archives and75 source pins agree across scales and
within each pre/post pair.118 screenshot hashes verify;each route has17 guarded
widget clicks,nine equal access snapshots and clean visible Quit/mainloop/root/
cursor/foreground/audio cleanup. No production change was needed in1234.

Unanswered admitted initial page/delivery,ordinary wheel/scrollbar,readable
summary/row/detail,two close→reopen cycles across pan and real HWND shrink/refit/
restoration are supported. Sequential text visibility remains the rule,not an
85% label-box exception or simultaneous whole-label requirement. Notifications
obscure some right-side image portions;do not claim entirely unobscured captures.
The post-reflow sequence exposes the explanatory ending. No new product defect.

Remaining ORIGINAL gap:plan115–118 requires original foreground HWND/PROCESS
identity before viewer/input. Observer216 saves HWND/cursor before input_play.main,
but process_identity is first called for the baseline at start_mainloop997,
AFTER the viewer is constructed/mapped. Later revalidation/matching restoration
uses that later identity;it cannot prove the missing pre-viewer process binding.
No harmful restoration/PID reuse is observed. Prior reviews' broad pre-run wording
is qualified by r3 without rewriting canonical reports or old review artifacts.

1. Audit observer capture ordering and existing viewer-entry/cleanup callers.
   Capture complete original HWND/process identity immediately with the HWND,
   BEFORE input_play.main/viewer construction;retain an immutable baseline with
   explicit phase/timestamp. Refuse unresolved identity before viewer/input.
   Revalidate at mainloop entry WITHOUT replacing the baseline,immediately
   before restoration,and compare final restored identity. Preserve all other
   pointer/PID/HWND/cursor/audio guards. No production change is indicated.
2. Freeze ONE corrected observer before fresh SERIAL BOTH-scale runs. Repeat
   the SAME original route:visible Start admits unanswered initial Kotar delivery;
   ordinary wheel/scrollbar and exposed controls read summary,row and detail;
   two close→reopen cycles total,one before pan/reflow and one after real safe
   HWND shrink/refit/restoration. Keep original access-only owner/script/quest/
   diary/page/presentation/delivery observations,normal clock advancement and
   camera differences. No reply,reward,private seeding or programmatic scrolling.
3. Retain exact exercised observer source and production/harness/finite input
   pins before/after EVEN on failure;whole-client sequential readable views,
   actual transitions,visible Quit/original-mainloop/root and immutable-baseline
   foreground/cursor/audio cleanup. If observer changes after one final-scale
   run,repeat that scale before joining. Keep new paths immutable. Avoid covered
   relevant text through bounded observation,not global OS/security/config changes.
   Local observer repairs stay within this milestone;no review per obstacle.

1233's product scale2 hash correction is present;old scale pins/reports remain
unchanged. Its scale1 attempts1–4 and scale2 attempts5/6 remain immutable FAILs;
attempt1 foreground restoration failed.1232's overlapping scale2 gate failure
also remains failed.1234 PASS labels stand for the executed checks,not original
full-cycle acceptance. Do not repin or reconstruct historical sources.

Scale2 restores its prepared taller normal geometry before maximizing,not its
original short remembered rectangle;scale1's transient normal window extends
below the desktop. Original maximized-fit restoration is supported;arbitrary
undersized dialogue fit is not required. Native semantics and unmodeled RNG
remain unknown. No C056 matrix/native/source/owner campaign or new product
behavior required. Optimization unmeasured;this is the SAME C057 outcome.

## Boundaries, ownership and review

No new inventory HUD/source/callback hunt,native layout,grant/equip/use/trade,
weight/capacity,actor admission,world/travel/save/combat work or renderer redesign.
Do not revive C039/C040/C045/C049/P382/C052/C053/C056 acceptance or repair historical
receipts. This bounded navigation outcome must stand independently.

Default owns implementation,evidence,STATE/sole NEXT and appended start/reports.
Strategist owns plans/review/archives/reset/transition;reporter owns RESULTS_RU.
This reviewer performs no implementation,RE,runtime,tests/builds,other agents,
application,staging or commit. LOOP stable;no policy change.

Review at3 new starts after1234/by1237,or early ONLY on achieved outcome,materially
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

Review:reviews/review-RE-C057-r3.md;decision:revise_approach,acceptance_met:false,
cycle_closed:false,project_complete:false. No C057 cycle close or reporter.
Verbatim r3 plan/reports archived BEFORE replacement under reviews/archive/RE-C057/;
revision3-closure.json preserves1231–1234,canonical body hashes and open-cycle status.
Recovery:reviews/transitions/RE-C057-r3-to-r4.pre-revision.json.
Ready REVISION receipt LAST:reviews/transitions/RE-C057-r3-to-r4.json.
REPORTS changes only its first machine header;all later bytes remain unchanged.

Default verifies actual bridge role/definition/success/usage/nonempty result and
binds this review to the real agent_id in workflow status,then verify-revision,
aligns factual STATE/sole NEXT at1234,applies revise and checks status. Observed
status had review:null;do not launch another reviewer for this completed decision.
No verify-transition/activate/reporting/reset. First substantive1235 only after
live shared gates;NEXT is the remaining SAME C057 final both-scale route with
pre-viewer immutable process-identity baseline. C056 CLOSED PARTIAL and prior
acknowledged reporting remain unchanged;whole project incomplete.

