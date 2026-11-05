# RE-C152 r4 final review — CLOSED PARTIAL at 10/10

**Decision: close_partial; acceptance_met:false; cycle_closed:true; project_complete:false.** Full range1659–1668, ten unique starts, final interval1668 (1/1). All ten canonical outcomes remain COMPLETED; cycle acceptance is a separate verdict. No extension or renamed residual.

## Independent assessment of the four original groups

Explicitly read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md, live STATE/plan/REPORTS/status, LOOP/global/user actions, r3 review, product evidence1665–1668, final terminal/shared presentation/publication code, terminal/desktop regressions, strict probe and JSON, envelope producer/JSON, and relevant checkpoint conventions. No workflow CLI, product program, game, debugger, input, test, build, formatter or child agent was run. Verification here is selective artifact/source review and mechanical archive/hash/accounting checks, not new runtime acceptance.

1. **Ordinary configured invocation and authored output: supported.** The refreshed envelope retains actual argv, declared PID in the identity line, stdin/stdout/stderr and exit0 for five real children. The default target resolves L93_2.P292_Chernobogs_Guardian2; authored10082/[10086,568], PORT_ONLY and seed12345 are visible. Null pid_declared is a parser omission, not absence of a recorded PID.
2. **Carried write/reentry and user commands: supported; full shared lifecycle: incomplete.** The child selects568, prints committed soul_povtor=2, inspects that override in the live session, reopens source-derived10090/[568], dismisses and exits. Delivery generations1/active→2/inactive→3/active→4/inactive and clear-header hex are retained. Candidate presentation construction and local delivery reactivation are real improvements. `_retire` is now called on effectless completion and quit/EOF as well.

   **Code-read defects, not reviewer runtime observations:** `_retire` (placed_terminal.py205–222) only stores the clear bytes; it never feeds them to `DialoguePresentation.receive`. That receiver (interaction.py190–216) is what clears content/unsupported and synchronizes cached_id/mirror_id. The shared presentation therefore still retains its previous page after retirement. Quit/EOF call `_retire` but leave self.view non-null; this is also visible in the strict JSON's page10082 with inactive delivery and published:null. The claimed named effectless end is unreachable: choose returns `{'kind':'closed_without_page'}` at173–177, while run357 tests `result is None`; the dictionary falls to `_print_page`, which silently returns because self.view is None. The new effectless regression calls choose directly and never checks printed output. Retaining a clear header is not delivering it.
3. **Named refusals: supported for recorded examples; complete immediate withholding/recovery: partial.** The strict probe now sends the failed10086 and exact-restored10086 retry through run's stdin handler on the same object. Accept that correction. Its wrapper still raises BEFORE real_publish (publication_fault_strict.py32–37), so it never exercises publisher-mutated-then-failed presentation. snapshot40–51 omits full view/closed_view, last_reply and ALL presentation fields; only the separate method-level regression adds cached_id. The retained JSON has no full recovered snapshot. The probe first runs quit, then starts run AGAIN on the same object; both before/after snapshots already show page10082, delivery generation2/inactive and published:null. Equality proves only that small, already-retired snapshot at a pre-publisher failure. `publish_calls_total:2` counts wrapper entries, excluding restored publisher calls; one dictionary entry cannot prove commit/delivery nonduplication. The older ordinary-loop regression still retries BEFORE restoring its callable (test_placed_terminal.py252–262).

   Passing the real sdb.pak as scripts_pak remains genuine missing-dialogue-member refusal without input mutation. The regression124–145 still ends at quit; the1666–1668 directories contain only reports. No exact-source restoration and recovered ordinary consumption is retained. The envelope's missing_source is still no_such_level (target absence). Malformed/unoffered evidence captures one later inspect, not complete immediate snapshots at each refusal. No authoritative mutation is required merely to repair these observations.
4. **Process records: supported; finite consumed/product/session identity and agreement: partial.** Accept the new post-run equality for the three save/level/dialogue hashes and the one pre-run authored-text digest. `session_join` records the autonomous primary owner/environment, not the game session values returned by placed_session_inputs. No product file digest exists. The text/SDB identity is not rechecked after runs; keys10090/10133 used later are absent from the text pin. The envelope producer's claim that three inputs are the only dependencies contradicts the real SDB reader and configured session producer. Tests/docs still disagree with the effectless/retirement/retry behavior. This is not full original-group4 acceptance.

## Operational verdict and successor

Useful behavior exists: an ordinary foreground-free calculated dialogue with authored choices, a carried write and source-backed reentry. It is explicit packaged target selection, not a moved hero. No native actor/proximity/movement/timing/audio/RNG/variable persistence or native save/world parity; G2 and the project remain incomplete. Optimization **UNMEASURED**; no matched baseline or cost proxy exists. No user-only prerequisite; UA-C023-ATTACH remains optional/deferred.

Repeated fragmentation consumed1659–1661 on the subsequently retired CLI/fixture and1665–1667 on partial owner/probe/hash/inspect changes.1668 joins more pieces but repeats overstated completion claims instead of exercising the mutable publication edge and presentation clear. Reported850 OK is parent evidence, not reviewer-run acceptance. Six desktop decorators genuinely gate six tests, but the unguarded test184–187 still calls `_run('refuse')`; do not certify the whole module/default suite background-safe. Skipped desktop cases are not passes. C150/C151 remain CLOSED PARTIAL and acknowledged. No unsafe input delivery is alleged.

**Distinct successor RE-C153 r1/G5/N3:** explicit, resource/session-bound PORT_ONLY checkpoint continuity for the calculated guardian's committed progress across real process exit. Baseline/review1668, starts0/10, next1669, review by1671 or achieved outcome. This adds persistence that C152 explicitly did not claim; it is not C152 publication/safety recertification under another name. Scope the checkpoint to a closed guardian boundary, no active page or transient delivery/presentation serialization. Reuse existing checkpoint validation/atomic-write/path conventions without imposing Kotar/RL5 world models. Produce the actual finite dependency identity, integrate explicit save and fresh-process resume, then prove the same bytes are consumed to yield source-derived10090 with soul_povtor=2, with strict refusal/recovery and no autosave. Bundle producer/implementation/ordinary use, not a start per field or test floor. Detailed acceptance is in the next plan.

C152's unmet clear/effectless/mutable-fault/source-recovery/identity/suite-isolation obligations remain explicitly deferred, not accepted or silently added to C153. Repair only a demonstrated dependency of the new checkpoint path; no whole C152 rerun or native/input work is required.

## Transition and parent handoff

Final r4 plan/full REPORTS and all ten canonical bodies were archived byte-exact/canonical-hash-exact BEFORE any reset under reviews/archive/RE-C152/. Closure: reviews/transitions/RE-C152-r4-to-RE-C153.json, duplicated verbatim as archive/RE-C152/closure.json. Recovery: same transition stem.pre-transition.json. Ready receipt written LAST: same stem.receipt.json. Reporter inputs: reviews/archive/RE-C152/reporter-inputs.json.

Parent verifies actual completed specialist bridge provenance and receipt, runs verify-transition on the .receipt.json, aligns factual STATE/NEXT without rewriting owner files, then activate. Dispatch ONE existing @task C152 reporter with fresh parent-clock recorded_utc; verify/ack before1669. Reviewer did not activate, dispatch, stage or commit. Preserve Iteration1668, all canonical starts/outcomes,136 lessons/history, Iteration1411 and prior acknowledgements. Replace stale Current NEXT C152 r1 with C153 r1/G5/N3 baseline/review1668, cycle0/10, interval0/3, next1669/review by1671, pending C152 reporting until acknowledged. Record C152 CLOSED PARTIAL and the precise limits above; correct overclaims separately, never rewrite immutable reports/evidence.

GLOBAL_PLAN, USER_ACTIONS and LOOP are intentionally unchanged under the assignment's enumerated write boundary; their C152-open prose is historical/stale, not the current successor decision. This review, successor plan and ready receipt explicitly supersede that prose. No user assistance is required. STOP/mode/ownership/role routes unchanged; only operator clears STOP.

## Modified paths (exhaustive)

- reviews/review-RE-C152-r4.md
- reviews/archive/RE-C152/task-plan-r4.md
- reviews/archive/RE-C152/iteration-reports.md
- reviews/archive/RE-C152/iteration1659-report.md
- reviews/archive/RE-C152/iteration1660-report.md
- reviews/archive/RE-C152/iteration1661-report.md
- reviews/archive/RE-C152/iteration1662-report.md
- reviews/archive/RE-C152/iteration1663-report.md
- reviews/archive/RE-C152/iteration1664-report.md
- reviews/archive/RE-C152/iteration1665-report.md
- reviews/archive/RE-C152/iteration1666-report.md
- reviews/archive/RE-C152/iteration1667-report.md
- reviews/archive/RE-C152/iteration1668-report.md
- reviews/transitions/RE-C152-r4-to-RE-C153.json
- reviews/archive/RE-C152/closure.json
- reviews/archive/RE-C152/reporter-inputs.json
- reviews/transitions/RE-C152-r4-to-RE-C153.pre-transition.json
- AUTONOMOUS_RE_TASK_PLAN.md
- AUTONOMOUS_RE_REPORTS.md
- reviews/transitions/RE-C152-r4-to-RE-C153.receipt.json
