# RE-C128 r1 review — tag-15 store kept fail-closed with reason; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C128`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. Both canonical
starts/reports 1569–1570 preserved verbatim (COMPLETED x2). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1568,
final review baseline 1570, counted 2/10 (interval 2/3). Eight ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and both canonical
bodies. No harness reruns, no re-analysis, no product/game/debugger/
research, tests/builds/formatters, other agents or advisor sessions,
staging or commits by reviewer. REPORTS markers carry the two
body_sha256/started_utc values: 1569 `096d307b...` start
`2026-11-02T19:59:42.799342+00:00` COMPLETED; 1570 `3347ee1e...` start
`2026-11-02T20:10:01.275959+00:00` COMPLETED. `review` pending on this
cycle only (`RE-C128 r1 early review`), `reporting:null`: no other pending
gates; `active_cycle` RE-C128.
Evidence `evidence/product-iteration-1569.json` and `-1570.json` exist and
agree with their REPORTS bodies. Selectively verified: `tests/`
`TestTag15StaysRefused` present and asserts the named refusal
`unsupported tag-50 operation 23/15`; verified prior capture
`runs/iteration903-tag2-consumer/query-console.log` lines 218–221 (manifest
`status:passed`, positive control true) shows `FUN_1403A010` case `0xf`
evaluates both children and returns the second; `runs/`
`iteration1570-c128-ctor/query-console.log` lines 184–185 show the
constructor writing the record dword into `+0x3C` with a `0..0x32` switch,
while its manifest records that query itself unverified
(`positive_control_found:false`, address inside `FUN_1403E020`) exactly as
the 1570 report states. Suite `748 OK` is reported, not rerun here.
Working-tree modifications outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1569 SUPPORTED the scope half. The packaged tag-15 record (tipograf node
   **860**) carries only the operand links `0x10`/`0x14`; the store node
   **858** is `tag 50 {0x10: "item", 0x14: node 860}` with no comparator
   selector in the file. Prior evidence stands: 1527 validated only tag
   10/11 sense and left tag 15 unimplemented; C123 withdrew the
   `0x1201BC7F` provenance claim. Product: one negative-contract test
   (`TestTag15StaysRefused`) pinning the named refusal so a later refactor
   cannot silently turn an unverified tag into behaviour; floor 35→36,
   suite **748 OK** (was 747). No behaviour change.
2. 1570 SUPPORTED the provenance half and corrected 1569's wording. Node
   constructor **FUN_1403E020** copies the record dword into `node+0x3C`
   and switches over `0..0x32` while resolving links, so `+0x3C` is the
   **tag**, not a separate comparator code. **FUN_1403A010** case `0x0F`
   evaluates both operand children and returns the **second child's
   value** — no comparison in that arm, corroborated by the verified 903
   capture above. Packaged record and save select no comparison sense;
   1527's order reversal is the only hint and no supported page traverses
   a tag-15 node. No product change; tag 15 stays refused; suite 748 OK.
3. Acceptance check. Item 1 NOT MET by design: no comparison class is
   joined because the sense is not derivable from package or save, and a
   port implementation would be a guess. Item 2 MET: only the guard test
   moved; no other port behaviour changed; no fabricated pages. The plan's
   "or record the reason" branch is what landed.

## Corrections and operational assessment

- 1569's "`+0x3C` is a loader-installed function pointer absent from the
  package" is corrected by 1570's constructor reading above; both reports
  stay verbatim, correction recorded here.
- 1569's "case bodies return FPU flag words" is narrowed: flag-word
  returns belong to other arms, not tag 15; the tag-15 arm returns the
  second child per the verified 903 capture.
- 1570's evaluator-arm claim is independently corroborated by that
  verified capture; its constructor quotes come from the kept
  unverified-query log and are stated as such, not as a verified query.
- No fragmentation: selector scope → provenance is one dependent chain on
  the same store node.
- Control discipline held: static reads, checkable packaged anchors, one
  guard test, one read-only query with verified cleanup; no game launch,
  input, debugger, memory writes, authoritative/legacy writes.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY
  refusal with named reason; no gameplay/input parity claimed.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
  slice is static queries plus existing tests, needing no
  foreground/input. Optional user actions cannot block it.
- Provenance note: packaged anchors (nodes 858/860) come from the 1569
  evidence; constructor/evaluator readings come from the 1570 log plus
  the verified 903 capture. Not re-derived here.

## Why close rather than extend or revise

The r1 plan named ONE stored-comparison class and allowed the
anchor-scoped unobservable reason as an honest close. It landed: the
record carries no selector, the tag field selects no comparison sense,
and the only hint (1527) was explicitly left unimplemented with no
traversing page to observe. Extending would spend coverage budget on a
runtime observation of a traversed tag-15 node — a different method and
boundary, named below as its own task — or on further static reads after
two reads already exhausted the packaged/save surface. Revising keeps
the same outcome but trades a distinct successor for refinement of an
already-guarded refusal (no differing tag-15 semantic was observed).
Decision: close PARTIAL at 2/10 with eight ceiling starts intentionally
unused, and reselect one coherent packaging-decidable successor below.

## Next slice (RE-C129 r1)

RE-C129 r1/G2/N3, baseline 1570, review baseline 1570, interval 0/3,
next 1571, review by 1574 (then 3/10), hard ceiling 10. Bind ONE
packaging-decidable hold-out class: the unsupported predicate operands 8
plus predicate tag 8 ×1 via the small-tag dispatch that reaches a `D_Say`
argument (1550's named next verification) — exact packaged anchors
(graph/member/node census plus the binary dispatch site) and the port
join through the existing evaluator predicate path with an observing
regression, or the exact anchor-scoped reason it stays fail-closed.
Successor alternatives in order: non-hero item owners + residual `item`
targets; tag-15 runtime-observation method as its own bounded task (needs
runtime, separate boundaries). Out of scope: tag-15 sense beyond reuse,
node-tag switch beyond the chosen target, operand/tag-21 semantics
beyond the chosen target, C100–C128 recertification beyond reuse. Static
reads plus one bounded product correction only; no game launch, no
input, no debugger, no memory writes; no authoritative/legacy writes;
run outputs under `project_root/runs/`. Only operator clears STOP. The
C104–C128 joins are not recertified here.

## Handoff

Final r1 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C128/task-plan-r1.md`. BOTH reports BEFORE
reset: `reviews/archive/RE-C128/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C128/closure.json`. Reporter inputs:
`reviews/archive/RE-C128/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C128-r1-to-RE-C129.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C128-r1-to-RE-C129.json`. ONE verified existing
@task C128 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1571. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1569–1570 canonical bodies (COMPLETED x2),
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1570, then activates successor RE-C129 r1/G2/N3. New review baseline
1570, interval 0/3, next 1571, review by 1574. C127 CLOSED PARTIAL
finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED
PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123
CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved;
C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1
preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL
finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116 CLOSED
COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114
CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL
finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2;
C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102
COMPLETED preserved. Reviewer does not edit STATE/status/RESULTS_RU/
product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_partial
cycle_id: RE-C128
current_revision: 1
final_revision: 1
original_baseline: 1568
review_baseline: 1570
counted: 2/10
N: 3
interval: 2/3
next: 1571
review_by: 1574
hard_ceiling: 10
preserved_iterations: [1569, 1570]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C128-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C128/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C128/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C128/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C128-r1-to-RE-C129.pre-transition.json
receipt: reviews/transitions/RE-C128-r1-to-RE-C129.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C128
reporter: one_verified_existing_@task_C128_reporter_before_1571
next_cycle:
  cycle_id: RE-C129
  type: unsupported predicate-operand/tag-8 hold-outs via small-tag dispatch to D_Say
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1570
  review_baseline: 1570
  latest_review: reviews/review-RE-C128-r1.md
state_next: RE-C129 r1/G2/N3 at 0/10, review baseline 1570, interval 0/3, next 1571/by 1574
unresolved_blocker: tag-15 comparison sense needs a runtime observation of a traversed tag-15 node (own bounded task); predicate 8+1 is the packaging-decidable successor
user_only_blocker: null
```
