# RE-C047 r1 review — retain the outcome; repair the lost control label

## Verdict

**revise_approach; cycle remains open; acceptance_met:false.** This is not a
cycle closure, successor cycle, failed Iteration1157, or reason to stop the
authorized run. Keep RE-C047/G6, original baseline1156 and its one completed
start1157. Authorize r2 with review_baseline1157/N3, next1158, review by1160
or achieved outcome. The remaining work is a local production-layout correction
and its consumer proof, not new RE or a renamed C046 campaign.

## Independently inspected behavior

Read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md explicitly, then live
STATE/sole NEXT, LOOP, plans, reports and workflow status. `python
tools/re_workflow.py status` returned review_pending for achieved C047 acceptance;
no reporting was pending. Reviewed product-iteration-1157.json, the canonical
report, final three smoke JSONs, baseline geometry, actual desktop captures,
production diff/callers, and retained1157 observer scripts without executing them.

- RL_5 final scales1/2 show unchanged1024×768/512×384 scenes on work area
  [0,0,1920,1032], live status, pan/follow and Quit above the scene, details below.
  Final scene/refusal screenshots and result hashes match the evidence record.
- Actual pointer/wheel paths show and hide the saved Hero record. Scale1 yview
  moves from[0,0.4293] to[0.5131,0.9424]. At scale2 the initial details already
  fit; its wheel does not initially move the view, while shown Hero details
  enlarge the scrollregion628 and the resulting view is[0.1990,1]. This is not
  two independently demonstrated initial overflow cases.
- Pan changes camera(176,294)→(160,294); supported click(74,81) settles at
  world(893,733). Occupied(65,74) produces the persistent readable refusal;
  the recorded synchronous notice and settled mover/destination prefix agree.
  Both final refusal captures visibly retain full scene, status and top Quit.
- Final JSONs record pointer Quit being sent, and the report/evidence record
  normal final exits. The retained observer schedules into the real mainloop,
  does not repack production widgets, and has a bounded failsafe. Its JSON is
  saved before the Quit release is dispatched; quit_release_seen is only set
  later in memory. Preserve final process output/exit information in the next
  verification rather than claiming that key exists in these saved JSONs.
- L1_3 shows initial dialogue and `Choose 0x3551: Я слушаю.`. Its whole-width
  geometry exceeds the work area, so the older whole-widget visible:false is
  not the accessibility verdict: actual center(970,195) is inside the work area
  and winfo_containing hits that reply. It was not clicked. Initial Start and
  Quit were pointer-used. The movement=None follow-control repair is present.
- The first scale2 timeout and earlier L1_3 exception do not invalidate these
  final observations; they stay in attempt history. No native game was run.

## Why complete closure is premature

The production diff removes `text='Preview BoilingBlood effect frames
(PORT_ONLY)'` from spell_button at replay/input_play.py:3330–3333, retaining
only its parent and callback. No later spell_button text assignment exists in
the inspected callers. Final desktop captures show an unlabeled small button
between checkpoint and Hero controls. This loses the discoverable identity of
an existing control while repairing layout. The original plan requires existing
controls/provenance to remain accessible and explicitly forbids deleting
functionality to fit. A wired but blank button is not that consumer surface.
Restore its existing label; no spell mechanics or effect reconstruction is needed.

Evidence qualifications to repair in the same local pass:

1. baseline-scale1.json names desktop hash
   dfcc48c2eb09f35a846e6fffd1ff39430924238be5a7b5632f258c1e1bd98819;
   the file now at that path hashes
   947ace2cd8c6a8dab4e9a48f5d52f09b04044f3bbff88ad33748ff8712977d22,
   matching the newer evidence ledger, not the older geometry JSON. The PNG
   itself still visibly clips details at the taskbar. Keep both records as
   different observations; do not present them as one exact baseline capture.
   The defect is already documented; no native launch or baseline rerun is
   required just to repair this provenance description.
2. Final smoke JSONs pin their images but contain no production/input revision
   manifest. The same-final-revision assertion is reported, not independently
   established by those JSONs. Pin the corrected production files and actual
   selected inputs before/after the final runs; retain all output under new
   names rather than overwriting1157 captures. No exhaustive filesystem audit.

Current inspected input_play.py SHA256:
185418458c0a3f2224dfb67a64ad11bf6dd1c0653aef51e74cfc0a4fd57edcf7.
Current README SHA256:
fe5d8ca088ef55a2636e4d60d05eb8956e26c63055c87c0934dfb786fc944848.
These are review-time identities, not reconstructed historical pre-run pins.

## Executable continuation and limits

Restore the ordinary preview control's descriptive text; inspect affected pack/
refresh callers for comparable accidental loss without broad refactoring.
Use the unchanged original C047 acceptance at both scales on one corrected,
recorded production/input revision. Add one actual pointer open/close of this
existing preview to demonstrate it is discoverable and still operates. Retain
final process return/exit/failsafe/callback information and machine-readable
post-mainloop Quit observation. Repeat only the shared L1_3 initial/reply-center/
Quit smoke, not its branch/native/checkpoint research. Default can finish all of
this in one start; N3 is a maximum, not a quota, and success merits early review.

This remains PORT_ONLY UI usability. No native UI/camera/animation parity,
movement-contract extension, natural actor admission, general navigation,
whole-world save, combat/equipment/trade or whole-project completion. C046 and
other partial closures stay unchanged; a current C047 pointer-Quit proof does
not retroactively finish a historical C046 matrix. No comparative optimization
measurement: final reported wall times15.15s/14.87s/8.68s describe different
sessions, not baseline-versus-fix performance. The actionable bottleneck here
is lost control text and incomplete durable run binding, not another subsystem.

## Owner artifacts and default STATE/NEXT alignment

Verbatim r1 plan/reports and revision-only disposition are under
reviews/archive/RE-C047/. Ready revision receipt is
reviews/transitions/RE-C047-r1-to-r2.json; recovery preimage is the adjacent
.pre-revision.json. **No cycle closure, report reset, activation or reporter.**

Parent independently verifies bridge role/definition/execution/usage/result,
then verify-revision, aligns STATE/sole NEXT and applies revise/status. Keep
high-water1157 and the completed canonical report exactly once. State that1157
proved the listed bounded behavior, while independent review found the blank
preview control and qualified baseline/revision joins; cycle acceptance is not
yet met. Replace pending-dispatch NEXT with C047r2/G6,N3,baseline1156,
review1157,new0/3,cycle1/10,next1158,reviewby1160; restore named preview and run
original final ordinary consumer proof. Remove stale claims that workflow gates
are clear while review is pending. C046 reporting is already acknowledged;
do not repeat it. Keep the earlier partial verdicts, interrupted1156/1122 and
C043 completion unchanged. No user-only blocker or new approval gate.
UA-C023-ATTACH remains optional/dormant; UA-OMO-VERSION fulfilled. Live mode,
STOP, ownership and native-driver gates remain default's responsibility.

Reviewer did not edit STATE/status/results/implementation/evidence/LOOP, launch
runtime/tests/builds/agents/drivers, or stage/commit. Parent runs final workflow
checks after owner completion. This receipt cannot certify its own role execution.
