<!-- re-plan {"cycle_id":"RE-C616","revision":4,"status":"active","type":"header-8 companion-follow discrimination (918 on class-5 742) + conditional scoped port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2786,"review_baseline":2794,"N":2,"latest_review":"reviews/review-RE-C616-r3.md","cycle_hard_max":10,"next_iteration":2795,"review_by_iteration":2797,"review_by_exclusive":true,"review_due_after_iteration":2796,"operator_loop_command_required":true,"authorized_game_sessions":2,"planned_game_sessions":1,"game_sessions_max":2,"game_launch_allowed":true,"game_launches_max":6} -->
# RE-C616 r4/G3 - Deciding why the companion followed: 918 on a class-5 relocation

[Review r3](reviews/review-RE-C616-r3.md) · [r3 plan](reviews/archive/RE-C616/task-plan-r3.md) · [r3 reports](reviews/archive/RE-C616/iteration-reports-r3.md) · [Revision disposition](reviews/archive/RE-C616/revision-r3-to-r4.json)

**r3 verdict: ACCEPT 2792-2794; revise in the same cycle for the
final interval.** Both r3 questions are decided: class 5 tests
attention (742 returned at displayed attention 1; class 16's only
worn exemplar carries the sentinel word, so it rests on that
inference plus the class-5 measurement), and header 10 has no own
rule - worn ammo follows a header-3 weapon's relocation event
only (2793a stays worn with 713 pre-bagged; 2794: a header-4
relocation left 919/920/921 worn). The port carries both decisions
and matches native totals on every r3 load except one recorded
residue: on the 2793 class-5 load the native worn losses were
[742, 918] while the port drops only [742] - the worn companion
918 (header 8, no requirement block) followed 742 natively, the
same edge class as 919 at r2, left unimplemented. r4 decides
whether 918's follow is bound to 742's relocation event or is an
own header-8 rule, and corrects the port only for what is decided.

## Outcome

One coherent final pass inside the two remaining cycle starts:

- **Decide the 918 dependency.** Offline first: scan the corpus
  and retained resaves (including 2793's) for any
  already-discriminating worn-918 case. Then pre-register and
  run the discriminating crafted native loads on the demonstrated
  slot2 route (330 was moved worn in 2791; 713 was pre-bagged in
  2793a): (a) base slot2 with 742 placed in the backpack and 918
  worn, sheet attention 0 (displayed 1; constitution/dexterity
  above their requirements, as in 2793c) - 918 stays worn =>
  event-bound follow of 742's relocation; 918 still moves =>
  header 8 has its own rule at these stats (its stat is not
  decided in this interval); (b) control with 742 and 918 both
  worn at sheet attention high enough to keep 742 (displayed
  >= 10) - both stay worn. Menu-save RAW groups decide; world
  clock verified; the in-game save needs the second confirmation
  click (2793 method note) - a stale first copy is discarded,
  never read as a result. If no supported placement for 918 worn
  without worn 742 exists, record that blocker verbatim for this
  leg and carry the boundary - no live-memory escalation.
- **Correct only what the decision indicates.** If 918 follows
  742's relocation event, extend `_group_gated_worn_mods` so a
  worn header-8 record follows a relocated header-5 record -
  the measured pair only, mirroring the header-10-on-header-3
  scope; 2794 already refutes a general companion rule. Re-pin
  fixture/test to native total worn-group losses (probe (c)
  [742, 918], plus the new loads) and keep test_save_corpus /
  saved_gate / test_hero_card green in the same pass. If 918
  moves on its own, make no port change: record the deciding
  observation and carry the port/native total mismatch as a
  named boundary with its stat undecided.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Stage any crafted saves under `runs/<id>/` only.
2. Offline scan for worn-918 placements; write the pre-registered
   discriminating loads (expected groups under each hypothesis)
   before any native load.
3. Conditional native discriminating loads; conditional port
   correction, fixture/test re-pin, focused checks, evidence
   record stating which observation decided. Pre-registration,
   loads and correction may merge across the two starts as the
   work allows (2793/2794 patterns); unused starts are not spent
   once acceptance or the placement blocker is reached - request
   early review instead.

## Verification and limits

Focused checks: `python tests/test_save_corpus.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`,
`python tests/test_hero_card.py`; `tests/test_effect_rows.py` if
the gate reader changes.

Crafted sheet values and moved placements are artificial, not
admitted game states. PORT_ONLY hidden-Tk sampling on the port
side. G3 remains PARTIAL after r4 in every outcome: trigger time
inside load stays a named boundary (2790 static negative; no
re-opened hunt), classes 9/15/17 and header 8 beyond the single
918 exemplar stay unmeasured, the companion binding is read from
no field, and the class model stays exemplar-based (packer code
not recovered). r4 closes the cycle at its review: the hard
maximum of 10 is reached when both starts are spent, and an
early acceptance/blocker review closes it before that. No third
start under any outcome.

Withdraw root and children before updates. Runtime mutations only
under `runtime/disposable/work`; staged saves and run artifacts
only under `runs/<id>/`. Verify focus on the disposable game window
before any input; never input to another window. No authoritative
or legacy writes (the corpus scan is read-only), no visible-window
work outside the disposable game, no legacy access, no push, no
game data/PNGs/saves in commits. Protect unrelated changes.

Runtime scope is derived afresh from `AGENTS.md` and the live STATE
mode at `begin` (standing authorization), not inherited from any
earlier session's offline limit; the game-session counts above are
a work estimate, not the authorization. If a probe leg is needed
but the live mode at `begin` forbids the native route, record the
blocker and finish the offline leg rather than launching anyway.
Stop immediately for safety, STOP or a pause.

## Accounting

Cycle baseline **2786**; review baseline **2794** (the factual
STATE high-water at this revision). Starts 2787-2794 preserved
(8 consumed, all completed); hard maximum 10. N = **2** - the
starts the hard maximum leaves; a shorter interval is not
available and a longer one is refused by the ceiling. Start 1 is
the offline scan, pre-registration and conditional discriminating
native loads; start 2 is the conditional correction and consumer
acceptance (it may merge into start 1, as in 2793). First possible
start **2795**; review due when the second start above 2794 is
consumed (2796), earlier on acceptance or on the placement
blocker, and mandatory close at that review in every outcome.
Review r3: [reviews/review-RE-C616-r3.md](reviews/review-RE-C616-r3.md).

Count failed and interrupted starts against the hard maximum.
These are dependencies, not a quota. Repair local problems and
pivot within scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
