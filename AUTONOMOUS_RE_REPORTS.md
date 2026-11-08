<!-- re-reports {"cycle_id":"RE-C185","revision":1,"review_baseline":1861,"N":4} -->

# Active autonomous RE iteration reports

RE-C185r1/G5/N4; baseline/review1861; after verified activation and acknowledged C184 reporting: cycle0/10, interval0/4, next1862/review by1865. NEW order-bearing packaged cross-level journey persistence is PLANNED, NOT delivered. Existing l2_2_1→L2_1 travel preserves stored orders with unavailable membership; Save currently cannot represent that absent-owner order-bearing journey. Target actual producer→source-bound Save/changed-state Load→distinct resume→offered authored continuation, without fabricating roster/owner/native state.

C184 genuinely CLOSED COMPLETED finalr4; all four ORIGINAL bounded companion-checkpoint groups supported. All SEVEN COMPLETED1855–1861 starts and canonical reports archived VERBATIM in reviews/archive/RE-C184/iteration-reports.md; final r4 plan archived there as task-plan-r4.md. Final interval2/3, cycle7/10, three unused ceiling starts. Current/retained orders, retained1/absent distinctions, order-free replacement, retired stale result, distinct resumed continuation and nonvacuous writer/consumed-reader recovery accepted PORT_ONLY. Historical1859 false route/equal-byte retry and original52/21 verifier counts remain preserved with explicit corrections to53/23. Latest39/40 current declared pins match per manifest, verify.py changed through documented repairs; refusal log has five historical controls, one canonicalPID21140. One edge/scoped abstention/cached after-pins/launcher-env/omitted historical identity/optional artifact-test limits stay explicit. Module143 OK is parent-reported review-window execution, not strategist rerun.

Parent verifies authentic strategist bridge and ready reviews/transitions/RE-C184-r4-to-RE-C185.receipt.json via verify-transition, aligns sole STATE/NEXT preserving Iteration1861/history/lesson high-water, activates, then completes ONE verified acknowledged C184 reporter using reviews/archive/RE-C184/reporter-inputs.json with fresh parent-sampled recorded_utc BEFORE1862. This verified archive-backed reset is NOT activation; pending review/transition/reporting blocks RE. Begin BEFORE substantive work. No new RE starts in this metadata.

BACKGROUND ONLY; desktop terminally paused. No Tk/Tcl/game/DXWnd/focus/input/capture/native-memory/debugger/audio/retry/new driver. Mode/STOP/pause/owner/roles/authorization unchanged; only operator clears STOP. All deferred verdicts unchanged, no C171/C172 acceptance promotion or C179 commerce hunt; whole project incomplete, optimization UNMEASURED, no user-only prerequisite.

<!-- re-start {"iteration": 1862, "iteration_id": "Iteration1862", "cycle_id": "RE-C185", "started_utc": "2026-11-08T06:55:51.840299+00:00"} -->

<!-- re-report {"iteration": 1862, "iteration_id": "Iteration1862", "cycle_id": "RE-C185", "outcome": "completed", "body_sha256": "519ad28b890272cceb6b430d31c4aa2b77401d6824d462f02b9ebb15b02e2f48"} -->
Iteration 1862 makes stored orders survive the packaged cross-level journey — the capability C184 deliberately refused.

**What the old code did.** After `travel_to('L2_1')` the live session kept its orders but had **no roster authority** (`party: None`) and **no owner**, and `save` refused twice over: the journey profile demanded an earned owner, and any order-bearing save outside the companion profile was rejected.

**What schema 6 does.** A second, bounded representation: `calculated-placed-hero-ordered-journey-closed-progress-v2`, written only when the session has travelled the packaged `L2_1_e_L2_2_1` edge, still holds the authored stored orders, stands at one exact packaged destination speaker, and has **no** earned owner and **no** admitted destination roster. `owner: null` is a recorded value — absence is neither a missing key nor an empty owner — and the bounded `orders` block is the same one schema 8 uses.

**Order authority stays at the source.** Orders are validated against the **l2_2_1 companion admission**, never against the destination's unknown membership, on both the write and the read side. A non-member order, a foreign target, an owner-bearing document, a destination roster, an empty owner or schema drift all refuse.

**Measured in one held child** (`runs/iteration1862-c185/`, pid 10504, verify **24/24**): order-free companion 978 B → order-bearing companion 1044 B (schema 8) → `travel L2_1` → `speakers` (22 rows, proven read-only) → `speaker L2_1.P55_Korchma_Trader1` → the **offered authored close 4293** (`placed_close`; the page offers only 4293 and the remove-from-party 2661) → ordered journey **1428 B, schema 6, `owner: null`, orders `{Zemfira: 0}/flag 1`, entry `L2_1_e_L2_2_1`, target `(233,155)`**.

**Reader side**: `resume` installs level, target, entry point, orders, owner absence and unknown roster, retires `policy_result`, and reports decode failures as consumer refusals. A changed live state (code1/flag1) is replaced, not merged; `restart` discards the journey and orders while the bytes stay identical. All of that is covered by three focused tests and **146 module tests pass**.

**Three ablations bite**, and one of them exposed a harness defect of mine first: the launcher kept stale documents, so a refused save read an earlier file and the drop-orders ablation passed vacuously. The launcher now unlinks its documents, the save check names `doc-OJ.json`, and the ablations fail 5 / 2 / 5 checks respectively.

Limits: one route, one destination speaker of the 22 available, no return-graph sweep (1864), no script-owner moves, PORT_ONLY, desktop paused.
<!-- /re-report -->

<!-- re-start {"iteration": 1863, "iteration_id": "Iteration1863", "cycle_id": "RE-C185", "started_utc": "2026-11-08T07:08:05.567215+00:00"} -->

<!-- re-report {"iteration": 1863, "iteration_id": "Iteration1863", "cycle_id": "RE-C185", "outcome": "completed", "body_sha256": "182d9fac4382606d15078731bc413257b9ba100a9015f9eb74dca556b7253adc"} -->
Iteration 1863 joins the ordered journey to an ordinary consumer and proves the Load is discriminating.

**Two journey documents, byte-distinct** (`runs/iteration1863-c185/`, pid 21653, zero refusals): OJA carries `code1/flag1`, OJB carries `code0/flag1`, both bound to the same packaged route ends (`L2_1_e_L2_2_1`, target `(233,155)`). They are earned by two ordinary passes over the same producer: earn, travel, exact speaker, the offered close 4293, save.

**The Load is discriminating, not an echo.** The live state before the final load is `code1/flag1` at `l2_2_1` — a different document's orders and a different level. Loading OJB installs `l2_1`, the target, the entry, `code0/flag1`, owner absence, unknown membership, a retired `policy_result`, and the adopted path; the document's bytes do not move.

**The inactive order is public.** The readout after the load says `roster: unavailable (no packaged party authority at l2_1)` and lists `L2_1.P143_Zemfira: code=0 flag=1 active=no` under `retained orders (membership unavailable, inactive; NOT an active companion and NOT counted above)` — an inactive retained order, not a fabricated companion.

**One offered action continues.** `open` republishes `Page 11654 (L2_1.P55_Korchma_Trader1)` and the authored reply 4293 closes it, with the orders unchanged afterwards.

**The ordinary way back is `restart`, measured rather than assumed**: a companion document cannot load into a journey context (the context guard refuses it), and the `L2_1 → L2_2_1` travel edge exists but has no placed person at its entry, so travel refuses. `restart` returns to `l2_2_1`, clears orders and entry, and keeps the journey bytes.

**Three ablations bite** — 1 (retirement), 2 (unknown membership installed as an empty roster), 1 (inactive line published as counted). The last one first hit the *noncurrent* message, a different literal, and passed; the record states that correction rather than presenting a clean-looking boolean. The verifier's own check was a weak prefix and is now the full published line.

No product file changed; the 146-test floor from 1862 stands. Limits: two documents on one route, no return-graph sweep (1864), PORT_ONLY, desktop paused.
<!-- /re-report -->

<!-- re-start {"iteration": 1864, "iteration_id": "Iteration1864", "cycle_id": "RE-C185", "started_utc": "2026-11-08T07:16:22.711363+00:00"} -->

<!-- re-report {"iteration": 1864, "iteration_id": "Iteration1864", "cycle_id": "RE-C185", "outcome": "completed", "body_sha256": "a77938810d0031033b3b0d52901a736b0ef896b973da0c164f8f71192360f8ca"} -->
Iteration 1864 adds the two edges the r4 method asks for, on the journey document rather than on the companion one.

**A nonvacuous writer retry.** `doc-X.json` is written four times: a code1/flag1 journey, then a code0/flag1 journey at the same path, then the code1 state again with the atomic replace faulted at call 5 (temp and target present, binding restored before the raise). The refusal leaves the file at the code0 bytes (`e016df2c…`), and the identical retry publishes `f7b0d3a7…` — **different bytes**, so the publication is real.

**A distinct ordinary reader.** A separate child (pid 19340 against the writer's 20912) resumes `doc-X.json` with `--resume-checkpoint`. The observer records the passive installed state **before the accepted auto-open**: level `l2_1`, orders `code1/flag1`, `party: null`, `owner: null`, `resumed: true`, path adopted. The auto-open publishes page 11654 with the roster still absent, and the authored 4293 close runs.

**A consumed-load fault.** The shim now wraps `decode_ordered_journey_checkpoint` — the journey's own decoder, not the companion's — runs the real decode first, and raises once with the binding restored before it. The reader's **only** refusal is that fault; the immediate pair is identical; the identical retry installs `l2_1`, `(233,155)`, `code1/flag1`, absence, unknown membership, a retired result and untouched document bytes.

**Two harness defects of mine surfaced and are fixed**: the shim pointed at the wrong decoder, and two ablation attempts silently matched nothing because the harness file is CRLF while my patterns were LF — plus one ablation that ran without re-running the child and read stale artifacts. All three are recorded; the published ablation results (4 and 3 failures) come from the corrected runs.

No product file changed; the 146-test floor stands. Verifier **25/25**. Limits: two edges, one route, one destination speaker; PORT_ONLY; desktop paused.
<!-- /re-report -->
