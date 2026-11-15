<!-- re-reports {"cycle_id":"RE-C244","revision":2,"review_baseline":2020,"N":3} -->

# Active autonomous RE iteration reports

RE-C244 r2/G1/N3 — same ordinary calculated diary integration, review at2020.
Original baseline2017; review_baseline2020; next2021, review by2023/before2024.
Three starts2018–2020 preserved below;2020 late begin remains disclosed.
Parent verifies bridge/verify-revision, aligns STATE, then revise; no activation,
cycle close, REPORTS reset or closed-cycle reporter for this revision.

C243 CLOSED COMPLETED at pinned-field/exact-gap scope, not installed diary or
native timing parity. FOUR starts2014–2017 and canonical reports archived
byte-verbatim in reviews/archive/RE-C243/iteration-reports.md; final plan
task-plan-r4.md; actual iteration_range[2014,2017] in closure.json.
Review reviews/review-RE-C243-r4-close.md.
Receipt reviews/transitions/RE-C243-r4-to-RE-C244.receipt.json.

New outcome: supported ordinary farewell installs existing calculated quest/
diary state, visible localized diary and atomic close/Restart-fresh lifecycle.
Request diagnostics/unsupported families and prior save contracts preserved.
No native acquisition/schema/inspector/proof finalizer. PORT_ONLY; optimization
UNMEASURED; project_complete:false. STOP/mode/owner/roles unchanged.

<!-- re-start {"iteration": 2018, "iteration_id": "Iteration2018", "cycle_id": "RE-C244", "started_utc": "2026-11-15T10:35:57.609923+00:00"} -->

<!-- re-report {"iteration": 2018, "iteration_id": "Iteration2018", "cycle_id": "RE-C244", "outcome": "completed", "body_sha256": "f5993bb252aacae9f3e15ec243c4c80156f2b845b2a9ad2e8db209a8f3e5b20d"} -->
# Iteration2018 — ordinary close installs calculated diary state (completed)

Added a pure close-time preparation hook to `PlacedSession`, invoked after the accepted effect/request calculation and before any live handle or container mutation. The terminal override resolves the actual emitted quest batch against the configured `sdb.pak` catalog, uses `GameClock.fresh()`, enqueues with `QuestRegistrations`, and drains into `DiaryRegistrations`. Installation happens only after the close assignment. Unsupported command families return None and stay request-only; restart clears calculated fields.

Observed on the ordinary fresh l1_3 farewell (13649/15021/13699): fields start None, close installs `calculated_quests.pending==()` and `calculated_diary` root482 with children `(483,)`, no completed child, value0, flag1. Restart clears both.

Tests: root group6/6 in7.769s; targeted terminal5/5 in18.339s. Not yet exposed through ordinary terminal output, no calculation-source fault/retry proof, no full snapshot/checkpoint re-exercise, full suite not run. PORT_ONLY; UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2019, "iteration_id": "Iteration2019", "cycle_id": "RE-C244", "started_utc": "2026-11-15T10:51:22.567215+00:00"} -->

<!-- re-report {"iteration": 2019, "iteration_id": "Iteration2019", "cycle_id": "RE-C244", "outcome": "completed", "body_sha256": "ffd58a2e5e644dc5a15ccb774242c0ae0e5eaf21ef54f6aeaae734e80bda1743"} -->
# Iteration2019 — ordinary diary readout and pre-install refusal (completed)

The terminal now prepares localized diary rows in the same pre-install calculation and stores them with the installed roots. A read-only `diary` command prints explicit empty state or root key/title/value/flag/partition/selector/date plus every child key/title and completed yes/no. It reads installed state, not the carried requests; extra arguments refuse.

Actual ordinary run (13649/15021/13699/diary/diary/restart/diary/quit): close once, two identical reads of root482 `Дорога в Марвию` value0 flag1 partition0 selector255 date11.05.1124 with child483 completed=no, then restart reopened Page16546 and the next diary read was empty.

Source-fault test replaced `QuestCatalog.from_pak` with an OSError before the farewell close. The close refused; view, closed_view, requests and diary remained unchanged; the exact callable was restored; the identical choose then installed root482/child483. This is in-process direct choose, not yet a held ordinary CLI child.

Tests: root group9/9 in15.858s; P551 request-only/restart contracts5/5 in20.432s. Post-close reentry, held-child fault and broader checkpoint stale-state audit remain. PORT_ONLY; UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2020, "iteration_id": "Iteration2020", "cycle_id": "RE-C244", "started_utc": "2026-11-15T10:56:10.910116+00:00"} -->

<!-- re-report {"iteration": 2020, "iteration_id": "Iteration2020", "cycle_id": "RE-C244", "outcome": "completed", "body_sha256": "08095f53cb11715cc9fcbd813f7c87b373555e0f2df79d3cec0f8737a9780374"} -->
# Iteration2020 — held fault, post-close refusal, restart lifecycle (completed)

Post-close reentry previously escaped the ordinary consumer as an uncaught `UnsupportedDialogueScript`. `open`/`choose` now catch that source answer with the existing refusal set, print a named refusal, and preserve closed state plus installed diary.

Held ordinary run with a one-shot `QuestCatalog.from_pak` OSError: first farewell close printed `Refused: calculated diary preparation refused: injected catalog source failure; state unchanged.`; the identical retry closed once and installed one root482. A following diary read printed exactly one root. Post-close `open` printed `Refused: path produced neither D_Say nor close request; state unchanged.` while the diary remained readable; `restart` reopened Page16546 and the diary became empty.

Acceptance mapping: calculated root482 value0 flag1 one child483 incomplete/no pending/localized; ordinary output observes empty/closed/two identical reads/post-close/restart; held one-shot source fault refuses before close and identical retry installs once. Limitation: fault injection is in the same held Python run, not an OS child with a preload harness; no broad snapshot/checkpoint stale-state audit; full terminal suite not run.

Tests: root group11/11 in21.688s; save contracts8/8 in0.450s and31/31 in1.678s. PORT_ONLY; UNMEASURED.

Late begin disclosed: substantive iteration-2020 work preceded the durable start; the start was recorded at reconciliation with its actual current UTC timestamp, not backdated. No second begin or report exists.
<!-- /re-report -->

<!-- re-start {"iteration": 2021, "iteration_id": "Iteration2021", "cycle_id": "RE-C244", "started_utc": "2026-11-15T11:04:19.881246+00:00"} -->

<!-- re-report {"iteration": 2021, "iteration_id": "Iteration2021", "cycle_id": "RE-C244", "outcome": "completed", "body_sha256": "b44b3af9a20fdaac50c398e1b58f53aeda986381e5b5521b91a3818889be6e65"} -->
# Iteration2021 — atomic refusal proof and snapshot lifecycle (completed, late begin)

The held-loop fault now restores the exact `QuestCatalog.from_pak` callable before raising, and records that restoration at the failure point. A pre-failure state tuple (view, closed view, carried requests, committed overrides, script owners, calculated quests/diary/rows) is captured inside the fault hook and equals the refused state after the close refuses. The identical second close then installs root482/child483 once.

`_snapshot_transition` now conditionally retains `calculated_quests`, `calculated_diary`, and `calculated_diary_rows`; `_restore_transition` restores them. A test clears the fields, restores the snapshot, and recovers roots/rows exactly.

Late begin disclosed: substantive repair preceded the durable start; the start was recorded at its actual current UTC timestamp, not backdated, with no second begin/report.

Tests: root group12/12 in23.750s. Limitation: the fault is a same held Python run, not an OS child/preload harness; no broad checkpoint stale-state audit; full terminal suite unrun. PORT_ONLY; UNMEASURED.
<!-- /re-report -->
