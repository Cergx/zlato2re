<!-- re-reports {"cycle_id":"RE-C263","revision":1,"review_baseline":2072,"N":4} -->

# Active autonomous RE iteration reports

RE-C263 r1/G2/N4 prepared — current-scene actor selection and interaction.
Baseline/review_baseline2072; first2073; review by2076 before2077.
No substantive start until parent verifies bridge and transition, aligns factual
STATE, activates and obtains ONE verified C262 closed-cycle reporter.

C262 CLOSED PARTIAL finalr2: TWO COMPLETED2071–2072 starts/reports and late2071
retained verbatim in reviews/archive/RE-C262/iteration-reports.md; final plan
task-plan-r2.md and closure.json verified before this reset. Real key paths
useful PORT_ONLY, but criterion1 parent camera/dialogue captures unasserted
and XY baseline late. Default appends correction; canonical evidence stays.
Missing proof frozen, not C263 target. Prior partial verdicts unchanged.

Review: reviews/review-RE-C262-r2-close.md.
Transition: reviews/transitions/RE-C262-r2-to-RE-C263.receipt.json.
Full suite unrun; UNMEASURED; project_complete:false.
STOP/mode/owner/roles/LOOP unchanged; only operator clears STOP.

<!-- re-start {"iteration": 2073, "iteration_id": "Iteration2073", "cycle_id": "RE-C263", "started_utc": "2026-11-16T17:07:01.828257+00:00"} -->

<!-- re-report {"iteration": 2073, "iteration_id": "Iteration2073", "cycle_id": "RE-C263", "outcome": "completed", "body_sha256": "fd92b6387e0d0a75f4442fefa70f05a01d031d3ffd075167eea1ffba56482671"} -->
# Iteration2073 — current-scene actor selection

The typed speaker Entry and implicit first-row fallback are replaced by a readonly Combobox fed directly from `PlacedTerminalSession.speaker_rows()`. Each visible label carries position, display name, person id and dialogue member, with duplicate person ids marked. Selecting a row stores its `person_id`+`position`; `Go to selected actor` re-resolves that exact identity in current rows, verifies the route's nearest row is the selected position, and only then opens. Travel, Load and Restart refresh rows and retire the selection; refusal paths no longer re-render, so photo and choice ids remain unchanged.

Observed in the fitted panel: widget selection of L1_2 `P741_priest1` at `289,59` opened page5224 and its current reply was consumed; selection while that page was open refused unchanged. After travel to L1_1 the old selection was retired and Go refused `select a current-scene actor row` unchanged. Selecting `P389_Crying_Guardian` at `38,51` then injected `walk_plan` failure restored the exact callable, refused with unchanged state/photo/choices, and the identical retry opened page2237; reply2238 set `CryindgGuard_povtor` to 3.0 exactly. Restart left `3354,643`; current Kotar row selection/Go opened fresh16546 and keyboard digit consumption remained once-only. Owner/requests/diary stayed equal except the declared guardian effect; map/Inventory/Journal remained usable.

Pixels: `runs/c255-acq-20261116T173320Z-3480-373400/save-shots/06a-priest-selected.png`, `06-priest.png`, `09a2-guardian-selected.png`, `09b-guardian.png`, `10-fresh-play.png`. Tests: gated5/5 in82.715s; narrow9 collected/4 UI skips/5 OK in29.112s. Late begin2073 disclosed. PORT_ONLY actor-selection widget behavior, not native pointer/hit-test, actor AI, collision/occupancy/navigation/animation or whole-world parity. Full suite unrun; UNMEASURED.
<!-- /re-report -->
