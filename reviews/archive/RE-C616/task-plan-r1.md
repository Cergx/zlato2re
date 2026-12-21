<!-- re-plan {"cycle_id":"RE-C616","revision":1,"status":"active","type":"native wear-check code binding + class-scope completion + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2786,"review_baseline":2786,"N":3,"latest_review":"reviews/review-RE-C615-r1.md","cycle_hard_max":10,"next_iteration":2787,"review_by_iteration":2790,"review_by_exclusive":true,"review_due_after_iteration":2789,"operator_loop_command_required":true,"authorized_game_sessions":3,"planned_game_sessions":1,"game_sessions_max":3,"game_launch_allowed":true,"game_launches_max":9} -->
# RE-C616 r1/G3 - Binding the two wear checks to their native code, and completing the class scope

[Review r1](reviews/review-RE-C615-r1.md) · [C615 closure](reviews/archive/RE-C615/closure.json) · [C615 r1 plan](reviews/archive/RE-C615/task-plan-r1.md) · [C615 reports](reviews/archive/RE-C615/iteration-reports.md)

**RE-C615 closed PARTIAL at two starts (2785-2786), r1 acceptance met.**
The group check applies each measured item class's own explicit
requirement: clothing constitution (297: 13, 381: 12) and header-4
weapon 702 dexterity 13, which relocated at displayed dexterity 2
while clothing stayed worn; attention was ignored at displayed 1 in
C614. The port gate was extended by class-bound stat
(`hero_card._group_requirement`) and pinned to RAW native groups.
Trigger time is unobserved: the bounded 2786 session found no
readable backpack view in the native UI and stopped per the plan's
stop rule; the port relocates in memory at load, matching both
measured end readouts. Two boundaries from that verdict are this
cycle's outcome, pursued by a different evidence type (native code)
instead of a fourth crafted-save probe round: the class model rests
on two exemplars plus one negative, and the packer's call timing
(load routine vs save-pack routine) is unknown.

## Outcome

One coherent pass - offline enumeration, native-code binding,
conditional probe, conditional correction, consumer acceptance:

- **Class enumeration first (offline).** Enumerate every wearable
  template class in the item-stats population and its requirement
  stats above the 1 sentinel, per class. A class beyond clothing
  (headers 12/14, constitution) and header-4 weapons (dexterity)
  carrying a distinct >1 requirement is a named probe candidate; if
  none exists, the class-scope question is settled by enumeration and
  no native probe is designed. Record the full table as evidence.
- **Bind both checks to native code (static route).** Locate the
  native routines behind (a) the sheet-effect gate (tail[10] +
  level//4, `hero_card._gated_worn_mods`) and (b) the group packer
  (explicit class-bound requirement write-out on save) on the
  supported static-analysis route, and read their call sites. The
  packer's call site decides trigger time: called from the load path
  means in-memory relocation at load (the port's current model);
  called only from the save-pack path means the port must keep groups
  as written until a save is packed. The code's class/stat table, if
  recovered, supersedes the two-exemplar model - label code-read
  confidence separately from native-observed confidence.
- **Probe only what enumeration or code names.** If enumeration (or
  the recovered code table) names an unmeasured class with a distinct
  >1 requirement and a supported crafted-save placement exists (the
  demonstrated 2784/2785 route: crafted save under `runs/<id>/`,
  native load in the disposable runtime, menu-save RAW group
  readback), probe that one class/stat. A weapon's strength
  requirement is probed only if some wearable weapon template carries
  it above the sentinel. No speculative probes for other stats.
- **Stop rule.** If the routines are not identifiable on the static
  route and enumeration names no probe candidate, record the blocker
  verbatim and close both questions as boundaries in this cycle. Do
  not repeat the UI membership hunt (bounded out in 2786) and do not
  escalate to live-memory structure hunting.
- **Correct only what evidence indicates.** If the code table, a
  probe, or the packer's call site contradicts the port gate, extend
  `_group_requirement` / `_group_gated_worn_mods` or move relocation
  to save-pack time accordingly, re-pin the relocation test to the
  measured/code-read expectations, and keep the saved_gate /
  hero_card consumers green in the same pass. If nothing contradicts
  the port, record the agreement and leave the gate as C615 left it.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Offline enumeration of wearable classes and >1 requirement stats;
   evidence table with the item-stats parser named.
3. Static location of both routines and their call sites; evidence
   record separating observed code facts from inference.
4. Conditional native probe for a named candidate only; conditional
   port correction, test re-pin, focused checks, evidence record
   stating per question which observation decided.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`,
`python tests/test_hero_card.py`; `tests/test_effect_rows.py` if the
gate reader changes.

Static code reads are labelled as such and are not native runtime
observations; crafted sheet values are artificial, not admitted game
states. PORT_ONLY hidden-Tk sampling on the port side. G3 remains
PARTIAL until the wear checks' scope and timing match the deciding
native/code records and the consumers stay green.

Withdraw root and children before updates. Runtime mutations only under
`runtime/disposable/work`; staged saves and run artifacts only under
`runs/<id>/`. Verify focus on the disposable game window before any input;
never input to another window. No authoritative or legacy writes, no
visible-window work outside the disposable game, no legacy access, no
push, no game data/PNGs/saves in commits. Protect unrelated changes.

Runtime scope is derived afresh from `AGENTS.md` and the live STATE mode
at `begin` (standing authorization), not inherited from any earlier
session's offline limit; the game-session counts above are a work
estimate, not the authorization. If a probe leg is needed but the live
mode at `begin` forbids the native route, record the blocker and finish
the offline/static legs rather than launching anyway. Stop immediately
for safety, STOP or a pause.

## Accounting

Cycle baseline **2786**; review baseline **2786** (the factual STATE
high-water). Zero starts consumed in this cycle; hard maximum 10.
N = **3** - a shorter interval for this concrete risk: the static
route either identifies both routines and their call sites or it does
not within one start, enumeration is offline, and the third start is
reserved for the conditional probe/correction and consumer acceptance.
First possible start **2787**; review due when the third start above
2786 is consumed (2789) or earlier on acceptance.

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
