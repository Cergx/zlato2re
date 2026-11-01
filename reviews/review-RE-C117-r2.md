# RE-C117 r2 review — operand-order decided, trigger source pinned; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C117`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All SIX canonical
COMPLETED starts/reports 1524–1529 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1523, final
review baseline 1529, counted 6/10 (r1 1524–1526, r2 1527–1529). Four
ceiling starts intentionally unused. No r3.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r2
plan/REPORTS/status, assignment and all six canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by
reviewer. REPORTS markers carry the six body_sha256/started_utc values
consistent with the assignment facts — no provenance variance to
reconcile. `reporting:null`: no pending reporting gate.

## What the r2 interval actually did (versus the r2 plan)

1. 1527 SUPPORTED order verdict, decided by experiment (the r2 step 2, in
   the only form the evidence allows). The RL_5 graph evaluated as-is for
   the configured state yields the natively observed page 886 with replies
   (892, 6645, 4391); re-evaluating with the tag 10/11 predicate results
   inverted (in-process monkeypatch of `_predicate`, restored afterwards,
   no file changed) raises `path produced neither D_Say nor close request`.
   The port's current sense is therefore the one consistent with
   observation — the 1526 flag is resolved in its favour, and the plan's
   "reversed → correct the port with a regression" arm does not fire.
   Derivation only: with client tag 11 returning 1 when the FIRST operand
   is greater while the port returns 1 when `actual (link 0x10) < expected
   (link 0x14)`, both hold iff the port's `0x10` operand is the client's
   SECOND child — offset-to-child correspondence reversed (`0x14` = child
   0, `0x10` = child 1). Under that reversal client tag 15 (`first <
   second`) equals the port's `actual > expected` (the tag-10 sense) and
   client tag 14 equals the port's `actual < expected`.
2. 1527 refused the r2 step 3 implementation, for the exact stated reason
   the plan's fallback demands. No supported page traverses nodes
   541/1027/1165, so implementing tag 15 would add an UNVERIFIED semantic
   no observation can check. The evaluator keeps failing closed loudly —
   the standing rule for unverified tags — so the acceptance arm "bounded
   14/15 implementation with a regression that fails before and passes
   after" is honestly unmet, not silently narrowed.
3. 1528 SUPPORTED trigger source with fired controls (not in the r2 plan,
   which deferred the r1 trigger route as fallback only — but it is the
   route the r1 review had left deferred, so executing it here is
   re-entry, not drift). Needle `p143_zemfira`, the Zemfira person key:
   exactly 1 hit in `levels.pak` (`levels\single\l2_2_1\l2_2_1.sef`), 0 in
   `scripts.pak` (expected: the member NAME carries the key, the payload
   does not). Fired controls: positive `hvarung` 6 hits in scripts.pak
   (the scan sees plaintext there), random 12-char noise 0 hits in
   levels.pak. The level SEF person record is thereby the dialogue trigger
   source — its `scr_dialog` field names the graph — and the port's
   `ZEMFIRA_LEVEL = 'l2_2_1'` is confirmed by packaged data, not assumed.
4. 1529 SUPPORTED in-tree pin of that source. New
   `test_level_sef_is_the_unique_carrier_of_the_person_key` scans every
   packaged levels.pak member for `p143_zemfira`, asserts the single
   carrier `levels\single\l2_2_1\l2_2_1.sef`, and runs a control needle
   (`Zemfira`) through the same walk first so an empty scan cannot pass.
   Suite 699 → 700 OK; floor 15 → 16. One self-checking test; zero product
   files changed across the interval.
5. Bounds kept: static reads plus one in-process port evaluation and one
   packaged-data scan only; no game launch, no input, no debugger, no
   memory writes; zero product files changed (only the 1529 test plus the
   run_all registration).

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all six verbatim.
- No fragmentation: 1524 census → 1525 latency → 1526 sense →
  1527 order verdict → 1528 trigger source → 1529 pin is one dependent
  chain across two revisions; the r2 trigger half re-enters the r1
  deferred route rather than opening a second campaign.
- Method note: the all-11 `RS_StartDialog` call-site census (level
  `core.scr`/`test.scr` across levels.pak: 11 calls, 11 resolved, none
  naming the Zemfira person or D143 graph) was verified read-only during
  this review through supplied paths only. It bounds the successor, not
  this cycle: the placed level person is now pinned, but the scripted
  trigger from a live scene into D143 is unbound — no core.scr/init.scr
  call names it, the `scripts.pak` payload carries no byte-level person
  key, and the only `scripts.pak` carriers are the annotation comment in
  `ally_sprite.scr` and the graph member itself. That absence is the
  honest anchor-scoped blocker for any entry-path claim.
- Captured/admitted/PORT_ONLY labels unchanged. No user-only blocker, no
  new approval gate. LOOP not stale.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.

## Why close rather than extend or revise

Why not extend: both r2 routes are now at evidence limits, not at budget
limits. The tag-15 edge cannot advance without an observation no
supported page provides (implementing it would manufacture the very
unverified semantic the fail-closed rule exists to refuse); the trigger
carrier cannot advance without the natural entry path the scripted-
trigger census does not contain. A third interval on the same outcome
would re-scan the same corpora or re-argue the same refusal — repeated
equivalent work with no useful in-plan alternative.
Why not revise: the remaining question — how the placed SEF person
reaches the D143 graph from a live scene (spawn line, level-script
trigger context, or a recorded absence of either) — is a replaced
outcome with its own anchor and surface contract (SEF-to-entry join),
not the same tag-15 evaluator edge. It deserves its own cycle ID,
baseline and acceptance rather than a renamed r3 that escapes the spent
interval.
Decision: close PARTIAL at 6/10 with four ceiling starts intentionally
unused, and reselect one coherent successor below.

## Next slice (RE-C118 r1)

RE-C118 r1/G2/N3, baseline 1529, review baseline 1529, interval 0/3,
next 1530, review by 1532 (then 3/10), hard ceiling 10. Dialogue entry
via level placement (SEF-to-entry join): from the pinned SEF person
record (`levels\single\l2_2_1\l2_2_1.sef`, person `L2_1.P143_Zemfira`,
`scr_dialog` key, native oracle `evidence/product-iteration-1049.json`),
bind the placed Zemfira person to a live scene entry — ONE
`RS_AddPerson_2` spawn line or per-level `core.scr`/`init.scr` trigger
context (or the exact anchor-scoped absence of one) — with the
alias/collision census over all 261 SEF (same display name / person id /
scr_dialog key elsewhere?) as the stated first producer. One entry only;
a second person or surface is a next-interval producer. Static reads
only; no game/input/debugger/writes; no authoritative/legacy writes;
run outputs under `project_root/runs/`. Only operator clears STOP.
Acceptance: ONE named SEF-to-entry record (spawn line or trigger
context, or the exact recorded absence) joined against the port's
visible Zemfira surface (`authored_dialogue` binding,
`test_authored_dialogue_key_comes_from_the_level_person_record`), or the
exact anchor-scoped blocker; no guessed addresses. Existing port behavior
unchanged unless a bounded defect with a stated visible contract is
corrected (with a failing-before/passing-after regression or a stated
reason it cannot); the C104–C117 joins are not recertified here.

## Handoff

Final r2 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C117/task-plan-r2.md`. ALL SIX reports BEFORE reset:
`reviews/archive/RE-C117/iteration-reports.md`. Disposition
(cycle_closed:true): `reviews/archive/RE-C117/closure.json`. Reporter
inputs: `reviews/archive/RE-C117/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C117-to-RE-C118.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C117-to-RE-C118.json`. ONE verified existing
@task C117 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1530. No reporter for a superseded revision (resolved,
cycle_closed:false).

Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1524–1529 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1529, then activates successor RE-C118 r1/G2/N3. New review baseline
1529, interval 0/3, next 1530, review by 1532. C116 CLOSED COMPLETED
finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED
PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL
finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2;
C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102
COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved. Reviewer
does not edit STATE/status/RESULTS_RU/product/evidence, dispatch,
activate, stage or commit.
