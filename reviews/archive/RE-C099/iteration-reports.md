<!-- re-reports {"cycle_id":"RE-C099","revision":1,"review_baseline":1452,"N":3} -->

# Active autonomous RE iteration reports

C099r1/G2/N3, original baseline1452, review baseline1452; ZERO starts/reports
(0/10), interval0/3, next1453/reviewby1455, hard10. Prior C098 inputs archived
BEFORE this genuine-cycle initialization:
final r2 plan `reviews/archive/RE-C098/task-plan-r2.md`, ALL three reports
`reviews/archive/RE-C098/iteration-reports.md`, closure
`reviews/archive/RE-C098/closure.json`.
C098 CLOSED COMPLETED finalr2 at3/10, acceptance_met:true (1452 final 19/19
joined persistence child; all five groups supported; seven ceiling starts
unused). Prior revision1 closure remains cycle_closed:false.
Review: reviews/review-RE-C098-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C098/.
Recovery: reviews/transitions/RE-C098-to-RE-C099.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C098-to-RE-C099.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT
at1452 preserving1450–1452/1411/history/136 lessons/all accounting, activates,
then ONE verified existing @task C098 report with fresh parent-clock UTC/
unique complete result/ack BEFORE1453. No reviewer activation/dispatch.

C097 CLOSED PARTIAL finalr5/G2 at9/10, acceptance_met:false.
All NINE canonical COMPLETED starts/reports1441–1449 are archived VERBATIM
and byte-verified BEFORE this genuine-cycle active-file initialization.
Intervals2+2+2+2+1; one ceiling start intentionally unused. Prior
revision1–4 closures remain cycle_closed:false.
New reunion choice15088 (offered only on reached15090; source close +
single povtor=10.0, member retained, code1 kept) and the 1449 16/16
joined boundary child stand. Groups1/2/3/5 supported; group4 partial
ONLY on the configured-save pin. No reunion defect alleged; missing pin
is carried by this successor, not parked. Parent-reported1436 terminal
32/32 stands; reported668 suite has unrelated Kotar pin failure, NOT
full PASS.

Review: reviews/review-RE-C097-r5.md.
Archives/closure/reporter inputs: reviews/archive/RE-C097/.
Recovery: reviews/transitions/RE-C097-to-RE-C098.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C097-to-RE-C098.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT
at1449 preserving1441–1449/1411/history/136 lessons/all accounting, activates,
then ONE verified existing @task C097 report with fresh parent-clock UTC/
unique complete result/ack BEFORE1450. No reviewer activation/dispatch.

PLANNED distinct outcome: admit the proven reunion boundary in the ordinary
Tk RL_5 viewer checkpoint path and prove it with actual both-scale Tk
consumer acceptance reusing 1452's joined route shape, with full viewer pins
including the configured save and continued settled play/current-camera talk
after Load. New viewer capability, not C098 recertification.

C096 CLOSED PARTIAL unchanged. C095/C094/C093 remain CLOSED COMPLETED.
Calculated CAPTURED/ADMITTED/PORT_ONLY; G2/G5/G6 and whole project
incomplete; optimization UNMEASURED.
UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled; no user-only blocker.
LOOP/roles/drivers/STOP/pause/mode/owner/input/protected roots unchanged;
only operator clears STOP; C089 clearance is not perpetual.

<!-- re-start {"iteration": 1453, "iteration_id": "Iteration1453", "cycle_id": "RE-C099", "started_utc": "2026-11-01T05:52:00.990920+00:00"} -->

<!-- re-report {"iteration": 1453, "iteration_id": "Iteration1453", "cycle_id": "RE-C099", "outcome": "completed", "body_sha256": "9847beec1a7f91b1efb1b83afc8d963daaa555dc4da20a4f44115e0b38d21384"} -->
# Iteration 1453 (RE-C099 r1) — reunion boundary in the real Tk viewer: COMPLETED

**Implementation.** `replay/input_play.py:_rl5_checkpoint_reentry_kind` now
admits the same bounded `'reunion'` kind as the terminal
(`L23_zevfira_povtor=10.0`, optionally with `HeroHasParty=2.0`, member
present). No new slot/schema and no gate widening. The viewer already wrote
any settled closed checkpoint; this makes the reunion save loadable, and the
completed state re-enters the authored page 886 because `povtor` reads 10.0.

**Real-Tk consumer proof at both fitted scales** (1 → 1024×768, 2 →
512×384), one real viewer per run, ordinary widgets only (Save/Load buttons,
ground-click marker, calculated choice buttons; no product callback
replaced):

order(4391→4443→568) → Save#1 (1208 B, `d2b9928e3703`, authored return,
code1 kept) → page 886 → 6645 → 900 removal → 15090 → 15088 reunion close →
**Save#2 writes 1252 B `a0271ca907d3`** (`povtor=10.0`, `HeroHasParty=2.0`,
member, code1) → faulted Load (named one-shot on the shared Load edge)
refused with the checkpoint bytes unchanged → retried Load applied,
classified `'reunion'` → **Save#3 byte-identical to Save#2** (exact
restore) → page 886 re-entry → dismiss → visible Quit. A no-Save companion
per scale leaves its checkpoint absent. 13/13 checks per scale, 4/4 per
companion, 9 screenshots per scale, finite pins stable (product, harness,
PAKs, scenarios, name capture, host config, configured save).

Tests: 92/92 across the checkpoint/delivery/terminal modules, including the
new `tests/test_rl5_checkpoint_boundary.py` (viewer/terminal classifier
parity) and the C098 reunion round-trip regression.

Records: `runs/iteration1453-c099-tk-viewer/acceptance.json`,
`viewer-scale{1,2}/{acceptance.json,acceptance-companion.json,screenshots}`,
`evidence/product-iteration-1453.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1454, "iteration_id": "Iteration1454", "cycle_id": "RE-C099", "started_utc": "2026-11-01T07:38:14.784651+00:00"} -->

<!-- re-report {"iteration": 1454, "iteration_id": "Iteration1454", "cycle_id": "RE-C099", "outcome": "completed", "body_sha256": "26ea8424a388c6bec57fa552932dc36ecf7a07da8dd186661c8ebeb7b77f9242"} -->
# Iteration 1454 (RE-C099 r1) — real-child Tk acceptance: COMPLETED

**Why.** 1453 ran the viewer in-process and reported the harness's own PID/argv;
the plan's consumer proof asks for the actual viewer process with real
argv/PID/exit/stdio and launch-time observation before imports. The 1453 route
is unchanged; only the harness topology and its wait mechanism changed.

**Change.** Each scale and kind now runs `replay.input_play --play rl_5` in its
own OS process. A launch snapshot of `sys.modules` is taken at the top of the
child module, before tkinter or any product import, and asserted clean
(`tkinter=False`, `product=[]`). The driver's blocking `update()`/`sleep` wait
was replaced with self-rescheduling steps: in the current environment the
blocking poll stalled the movement-tick chain (`turning` at the start cell for
20 s); with event-driven waits the settled walk completes and `walk_moving_
observed` is recorded.

**Result (both scales).** 15/15 checks each, 4/4 companions; PIDs 2252 and
11716 (exit 0, empty stderr), companions 8968 and 18644; 11 screenshots per
scale. order(4391/4443/568) → Save#1 1208 B `d2b9928e3703` → 6645 → 900
removal → 15090 → 15088 → Save#2 1252 B `a0271ca907d3` (povtor=10.0,
HeroHasParty=2.0, member, code1) → faulted Load refused with bytes unchanged →
retried Load applied (`reunion`) → Save#3 byte-identical → settled walk to cell
(76,84) → pan left (camera 160,294) → page 886 re-entry → dismiss → visible
Quit; companion leaves its checkpoint absent. Finite pins stable.

**Housekeeping rule.** `AGENTS.md` gained "Temporary game-resource copies and
cleanup"; the iteration-close section of
`docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md` now requires a dry run and explicit
per-file accounting. `automation.disposable.prune_reproducible_game_files`
removes nothing without an `accounted` entry with `finished: True` and never
under an `active` root; unaccounted/unknown/unfinished/active copies are kept
and reported. `require_free_space` refuses a full copy that does not fit.
`tests/test_disposable_resource_prune.py`: 12/12.

Records: `runs/iteration1454-c099-r1-child/acceptance.json` and
`viewer-scale{1,2}-{main,companion}.result.json`; evidence
`evidence/product-iteration-1454.json`.
<!-- /re-report -->
