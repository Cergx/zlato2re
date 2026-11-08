<!-- re-reports {"cycle_id":"RE-C186","revision":1,"review_baseline":1864,"N":4} -->

# Active autonomous RE iteration reports

RE-C186r1/G4/N4; baseline/review1864; after verified activation and acknowledged C185 reporting: cycle0/10, interval0/4, next1865/review by1868. NEW known-roster return-journey persistence is PLANNED, NOT delivered: actual packaged L2_1→L2_2_1 return WITHOUT Restart, exact companion speaker/current offered order, Save/changed-state Load/distinct resume with known source-backed roster and exact retained order/flags. Existing C185 schema6 explicitly represents unknown destination membership and refuses a nonempty admitted destination roster; measure and implement the new population coherently rather than dropping entry or weakening the guard.

C185 genuinely CLOSED COMPLETED r1, all four ORIGINAL bounded outward order-journey groups supported. All THREE COMPLETED1862–1864 starts/canonical reports archived VERBATIM in reviews/archive/RE-C185/iteration-reports.md; final plan archived as task-plan-r1.md. Final interval3/4 (N4, not assignment/STATE3/3), cycle3/10, seven unused ceiling starts. Schema6 owner:null/unknown destination roster with source order authority; changed-state ordinary Load, public inactive readout, distinct resumed offered continuation, different-byte writer retry and consumed-ordered-decode recovery accepted PORT_ONLY. Canonical1863 PID21652 corrects the report typo21653. The claim that return travel itself refuses for lack of a person at the entry is unestablished: no canonical return command; source travel_to has no placed-person lookup. Preserve all canonical bodies and explicit corrections.

Parent verifies authentic strategist bridge and ready reviews/transitions/RE-C185-r1-to-RE-C186.receipt.json via verify-transition, aligns default-owned sole STATE/NEXT preserving Iteration1864/history/lessons/accounting/corrections, activates, then completes ONE verified acknowledged C185 reporter using reviews/archive/RE-C185/reporter-inputs.json and fresh parent-sampled recorded_utc BEFORE1865. Archive-backed reset is NOT activation; pending review/transition/reporting blocks RE. Begin BEFORE substantive work. No RE starts in this metadata.

BACKGROUND ONLY; desktop terminally paused. No Tk/Tcl/game/DXWnd/focus/input/capture/native-memory/debugger/audio/retry/new driver. Mode/STOP/pause/owner/roles/standing authorization unchanged; only operator clears STOP. All deferred verdicts unchanged, no C179 commerce hunt or C185 count/hash/fault finalizer. Whole project incomplete; no native world-save/AI/GUI/commerce/parity; optimization UNMEASURED. No user-only prerequisite; optional UA-C023-ATTACH deferred, UA-OMO-VERSION fulfilled.

<!-- re-start {"iteration": 1865, "iteration_id": "Iteration1865", "cycle_id": "RE-C186", "started_utc": "2026-11-08T07:36:15.033083+00:00"} -->

<!-- re-report {"iteration": 1865, "iteration_id": "Iteration1865", "cycle_id": "RE-C186", "outcome": "completed", "body_sha256": "f7fea027ceee769c90ff13cdfdb851ce4bdada05dcfd773fe4ad3bead80d7727"} -->
Iteration 1865 gives the return leg its own representation — and corrects a claim I had been repeating.

**The return travel works.** `travel_to('L2_2_1')` from `l2_1` resolves the packaged `L2_2_1_e_L2_1` edge, arrives at `(32,94)`, **keeps the stored orders** and **re-admits the roster**. The C185 reviewer was right that my "return travel refuses because its entry has no person" limitation was unestablished: `travel_to` performs no placed-person lookup, and the placed-target requirement belongs to `open` and to the journey source binding.

**Schema 7 records the returned state.** Profile `calculated-placed-hero-ordered-return-closed-progress-v3`, with `owner: null`, the bounded `orders` block and an explicit `party` list that must equal the **admitted** roster on both write and read. Profile selection is exact: admitted roster → schema 7, empty/absent roster → schema 6 (the destination journey), anything else refuses.

**One held child** (`runs/iteration1865-c186/`, pid 8552, verifier **23/23**, zero refusals): order-free companion → order-bearing companion (schema 8) → `travel L2_1` (orders kept, `party: null`) → `travel L2_2_1` (return edge, roster re-admitted) → `speaker L2_1.P143_Zemfira` (target `(110,63)`, page 886, offering 892/6645/4391) → the offered close `892` → **save RET: 1466 B, schema 7, `owner: null`, `party: ['L2_1.P143_Zemfira']`, orders `code0/flag1`, entry `L2_2_1_e_L2_1`**. No `restart` appears anywhere in the route, which the verifier asserts by name.

**The guard is replaced deliberately.** The C185 refusal ("cannot represent an admitted destination roster") no longer fires for the admitted population; the 1862 test that pinned it now asserts the schema-7 write **and** that a non-admitted roster still refuses, so the change is explicit rather than an incidental test edit.

**Three ablations bite** — admitted-roster-treated-as-unknown 3, owner-absence-written-as-empty-owner 2, route-restarts-instead-of-returning 8. The module failure this iteration produced was my own 1862 test pinning the replaced guard; it is fixed and the full suite re-run.

Limits: one route, one companion speaker, no consumer Load of the returned document yet (1866), the offered close used is 892 (order-changing offers are 1866's subject); PORT_ONLY, desktop paused.
<!-- /re-report -->

<!-- re-start {"iteration": 1866, "iteration_id": "Iteration1866", "cycle_id": "RE-C186", "started_utc": "2026-11-08T07:55:35.853216+00:00"} -->

<!-- re-report {"iteration": 1866, "iteration_id": "Iteration1866", "cycle_id": "RE-C186", "outcome": "completed", "body_sha256": "9b75e170150b9683a60750766ca97eeb8c164ef303820e4d3dd316b5c5cb8694"} -->
Iteration 1866 joins the returned journey to an ordinary consumer and makes the Load discriminate.

**Two byte-distinct returned documents**, both schema 7, both 1466 bytes, differing exactly in the stored order: RETA `code0/flag1`, RETB `code1/flag1` — and both carry the admitted roster `['L2_1.P143_Zemfira']`.

**The Load is discriminating.** The live state before it is deliberately changed through ordinary actions: after RETB is saved, `open → 4391 → 4462 → 568` sets the live order to `code0`. Loading RETB then installs `code1` with the flag, the admitted roster, `owner: null`, a retired `policy_result` and the adopted path — the document's bytes do not move.

**The order is read publicly and then actually changed.** After the load the readout prints `L2_1.P143_Zemfira: code=1 name=CMD_ALLY_ALL_TARGET flag=1` with the roster visible, unlike the unknown-destination case. The offered action `open → 4391 → 4462 → 568` then changes the loaded order to `code0 name=CMD_ALLY_DO_NOT_FIGHT flag=1` while the roster stays admitted. My first draft of that continuation re-selected `code1` and the verifier's "must change" check caught it, which is exactly why that check is named that way.

One held child (`runs/iteration1866-c186/`, pid 9156), verifier **21/21**, zero refusals, no `restart` anywhere. Three ablations bite — orders not installed on Load 2, roster not installed 6, continuation keeps the same order 1.

No product file changed; the 148-test floor from 1865 stands. Limits: one route, one speaker, two documents differing only in the order; the distinct reader of this document is 1867; PORT_ONLY, desktop paused.
<!-- /re-report -->

<!-- re-start {"iteration": 1867, "iteration_id": "Iteration1867", "cycle_id": "RE-C186", "started_utc": "2026-11-08T07:58:27.035546+00:00"} -->

<!-- re-report {"iteration": 1867, "iteration_id": "Iteration1867", "cycle_id": "RE-C186", "outcome": "completed", "body_sha256": "4bb6a28b9fd7901c71b2265e29893a90376a449c52e2a6f151b46895568797eb"} -->
Iteration 1867 adds the two edges on the returned document and a distinct ordinary reader.

**A nonvacuous writer retry.** `doc-X.json` is first the `code0` returned document. After the live order changes to `code1`, the next save faults at the atomic replace (call 3, temp and target present, binding restored before the raise) and leaves the `code0` bytes in place; the identical retry publishes the `code1` document — different bytes.

**A distinct reader.** A separate child (pid 20436 against the writer's 4652) resumes it with `--resume-checkpoint`. The observer records the passive state before the accepted auto-open: level `l2_2_1`, orders `code1` with the flag, the **known** roster `['L2_1.P143_Zemfira']`, `owner: null`, `resumed: true`. The auto-open publishes page 886 with the same roster the document records — no invention in either direction.

**The continuation is authored and it changes the order.** `4391 → 4462 → 568` walks pages 886 → 4394 → 4512 and leaves the loaded order at `code0` with the flag kept.

**A consumed-reader fault.** The shim wraps `decode_ordered_return_checkpoint`, runs the real decode first, raises once with the binding restored before it. The reader's only refusal is that fault, the immediate pair is identical, and the identical retry installs the document with a retired result and untouched bytes.

Verifier **24/24**, three ablations bite (1 / 7 / 1). Two of my own slips are recorded: the first continuation ablation targeted `run.py` where the sequence does not exist, and an earlier crash lost the mutation summary, so all three were re-run cleanly.

No product file changed; the 148-test floor stands. Limits: two edges, one route, one speaker; PORT_ONLY; desktop paused.
<!-- /re-report -->
