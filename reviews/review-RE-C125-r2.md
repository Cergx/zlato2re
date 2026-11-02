# RE-C125 r2 review — reader bound and joined, store mechanism bound, tag-50 site scoped-negative; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C125`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All FOUR canonical
starts/reports 1560–1563 preserved verbatim (1560 COMPLETED, 1561
COMPLETED, 1562 PARTIAL, 1563 COMPLETED). No failed/interrupted/
research-only/unfinished IDs. Original baseline 1559, final review
baseline 1563, counted 4/10 (r1 1560–1562, r2 1563). Six ceiling starts
intentionally unused. No r3.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r2
plan/REPORTS/status, assignment and all four canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by reviewer.
REPORTS markers carry the four body_sha256/started_utc values: 1560
`e6251169...` start `2026-11-02T15:15:26.555183+00:00` COMPLETED; 1561
`b35ff4a6...` start `2026-11-02T15:46:02.540429+00:00` COMPLETED; 1562
`67bcb1da...` start `2026-11-02T16:32:22.892520+00:00` PARTIAL; 1563
`0cfcdf8f...` start `2026-11-02T17:03:49.984289+00:00` COMPLETED.
`review:null`, `reporting:null`: no pending gates; `active_cycle`
RE-C125 under `RE-C125-r1-to-r2`. Evidence
`evidence/product-iteration-1560.json` through `-1563.json` exist and agree
with their REPORTS bodies. Selectively verified: `replay/cs_dialogue.py`
unknown-name 0.0 arm with 12-name `PERSON_PARAMETERS` tuple;
`TestPersonParameterReader` (3 tests) and
`test_the_reputation_reader_moves_a_placed_page` (pinned page/replies);
`count_slava.py` / `slava_consumers.py` method shape matches census claims;
both 1562 Ghidra logs name FUN_140017E0 (2035 bytes) and FUN_140351EC
(377 bytes); 1563 `query-script.log` confirms FUN_14027494 (2140 bytes,
entry 0x14027494, body 0x14027494..0x14027CEF) with the paired
`+0x18` call at 0x140278E8 and `+0x1C` call at 0x14027909; disassembly text
corroborates `push 0x1408DF30` at 0x1400E988 / 0x1403524D with
`mov ecx,[0x1407F9A0]` adjacent, and the string pool binds 0x1408DF30 to
`scripts\dialogs_special\zlato_vars.scr` / 0x1408DEF8 to `scripts\dialogs`
(prior evidence + native rdata/disassembly, not re-derived here).
Working-tree modifications outside this cycle preserved untouched.

## What the r2 interval actually did (versus the r2 plan)

1. 1560 SUPPORTED the reader half. `RS_GetPersonParameterI` 0x04000000 →
   handler **0x140404F0**; result init 0.0 at 0x14040518 (float 0x140913E0);
   twelve compare sites 0x1404053B..0x14040773; REPUTATION arm 0x14040901 →
   `call 0x1400CC0C`; unmatched names fall through 0x140407A1 → epilogue
   0x14040937 returning 0.0. Census over all 555 `.cs`: 468 getter calls,
   `slava` written by 438 call-result rows (largest class after `result`),
   anchor `l4_1.p313_karcer_leader` nodes 1672/1748 (`REPUTATIUON`). Product:
   unknown names yield 0.0, known-without-source still fails closed.
   Red-before-green proven. Suite 736 OK.
2. 1561 SUPPORTED the consumer half. All 358 placed graphs evaluated twice
   on identical slot1 state with only REPUTATION moving; **13** flip replies.
   Pinned `l14.p238_volxv` at l14_1 (186, 88): page 14077, replies (14079,
   14080) at 0.0 vs (14078, 14080) at 100.0, as a passing test. Write
   address stayed OPEN at the predicate chain (FUN_1403A010, 44 refs, outside
   call 0x1403D972 in FUN_1403D944 ← FUN_14038904). Gap recorded, no address
   invented.
3. 1562 PARTIALLY closed the store gap with the mechanism, not the site.
   Named-variable store = manager `[0x1407F9A0]`, vtable **+0x18 read /
   +0x1C write** (name pointer + double). Concrete writes 0x14043269
   (LastPhrase, name ptr 0x14091C64) and 0x14001EF4 (name `[ebp-0x540]`,
   value `[ebp-0x548]`) inside FUN_140017E0, entered from FUN_140351EC and
   0x1400E993. Tag-50 assignment call site still unbound; no VA claimed.
   No product change.
4. 1563 SUPPORTED the anchor-scoped negative the r2 plan allowed as its
   alternative. Scanned all **33** `call [reg+0x1C]` sites; **9** preceded
   by direct `mov ecx,[0x1407F9A0]`. Seven pass static engine names
   (bOpenDoor/bStateDoor/bOpenTrigger/torch), plus LastPhrase at 0x14043269
   and the LastAnswer writer at 0x14043AAE; 0x14027909 builds its name in
   `[ebp-0x144]` inside FUN_14027494. FUN_140017E0 is **not** the
   assignment: entered at 0x1400E988 with `mov ecx,[0x1407F9A0]` and `push
   0x1408DF30` = `zlato_vars.scr` (caller region also holds 0x1408DEF8 =
   `scripts\dialogs`), so its `+0x1C` writes are load-time variable
   definitions. Therefore the runtime assignment does not reach the manager
   through a direct manager load; it must carry the manager in a register
   obtained elsewhere. Bounded vtable-slot scan cannot bind it without the
   interpreter's own `this`; **no VA claimed**. Suite 736 OK, placement 18
   OK unchanged.
5. Acceptance check. Item 1: named variable (`slava`) ✓, reader ✓,
   packaged anchor ✓, packaged consumer ✓, fail-closed ✓ — write address
   half-met (mechanism + two sites ✓, tag-50 call site ✗ with reason).
   Item 1 therefore PARTIAL. Item 2 MET: only bounded change is 1560's
   unknown-name default with its observing regression; corpus counts
   unmoved; no other port behavior changed.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all four verbatim,
  including 1562 PARTIAL.
- No fragmentation: reader → consumer join → store mechanism → bounded-out
  is one dependent chain on the same `slava` producer across intervals.
- Control discipline held: static reads, disposable Ghidra copies
  (`cleanup_verified`, `content_unchanged`), unit tests only; no game
  launch, input, debugger, memory writes, authoritative/legacy writes.
  Unknown→0.0 is the native default (proven fall-through), not a weakening;
  known-without-source still refuses.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY join
  through the existing evaluator; native page/reply pairing PORT_ONLY; no
  gameplay/input parity claimed. No fabricated pages.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
  slice is static queries plus existing tests, needing no foreground/input.
  Optional user actions cannot block it.
- Provenance note: 1563's loader exclusion reuses the string-pool binding
  (0x1408DF30 = `zlato_vars.scr`, 0x1408DEF8 = `scripts\dialogs`) and the
  0x1400E988 call shape from prior evidence/disassembly; the new work is
  the 33-site scan, the 9-site manager-direct subset, and the FuncAt
  0x14027909 confirmation. No double-counted proof.

## Why close rather than extend or revise

The r2 plan asked to bind the tag-50 assignment call into manager +0x1C or
record the exact reason it is not reachable. The second alternative landed
with evidence: direct-load scan exhausted (33 sites, 9 manager-direct, none
the runtime assignment), loader excluded (FUN_140017E0 = load-time
definitions from `zlato_vars.scr`), mechanism carried in a register
obtained elsewhere. The only remaining lever inside the same outcome is
the interpreter's own `this` provenance — a different dataflow method, not
another bounded scan. With 4/10 consumed and the reader contract already
joined to the port (unknown-name 0.0 shipped, 13/358 consumer flips pinned,
mechanism + sites bound), extending would spend coverage budget refining an
already-usable analogue: the port already writes `state[name] = value` as
the manager-write analogue, and no differing store semantic was observed
to correct. Revising the approach keeps the same outcome but trades a
coverage-gaining successor for provenance depth with zero new pages.
Decision: close PARTIAL at 4/10 with six ceiling starts intentionally
unused, and reselect one coherent coverage successor below. The tag-50
`this` path stays an explicit open edge for a future interpreter cycle, not
a silent drop.

## Next slice (RE-C126 r1)

RE-C126 r1/G2/N3, baseline 1563, review baseline 1563, interval 0/3,
next 1564, review by 1566 (then 3/10), hard ceiling 10. Bind ONE
coverage-gaining hold-out class that does not depend on the tag-50 `this`
path — first the random-range call-result targets (`nap_dlg` 7 +
residual `money` 1, handler `RS_GetRandMinMaxI` 0x0700000A → 0x14041BF8
from the C120 table): handler addresses, exact packaged anchors (among
them `l1_2.p396_tipograf_leader` for the residual `money` random call),
and the port join through the existing evaluator with an observing
regression — or the exact anchor-scoped reason the native random value is
unobservable from save/packaged inputs (explicit fail-closed analogue, no
invented determinism). Successor alternatives in order: unsupported
predicate operands 8 + tag-8 1 via a small-tag dispatch reaching a `D_Say`
argument; non-hero item owners + residual `item` targets. Out of scope:
tag-50 `this` provenance beyond reuse, node-tag switch beyond the chosen
target, operand/tag-21 semantics beyond the chosen target, C104–C125
recertification beyond reuse. Static reads plus one bounded product
correction only; no game launch, no input, no debugger, no memory writes;
no authoritative/legacy writes; run outputs under `project_root/runs/`.
Only operator clears STOP. The C104–C125 joins are not recertified here.

## Handoff

Final r2 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C125/task-plan-r2.md`. ALL FOUR reports BEFORE reset:
`reviews/archive/RE-C125/iteration-reports-before-close.md`. Disposition
(cycle_closed:true): `reviews/archive/RE-C125/closure.json`. Reporter
inputs: `reviews/archive/RE-C125/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C125-to-RE-C126.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C125-to-RE-C126.json`. ONE verified existing
@task C125 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1564. No reporter for a superseded revision (r1 revision
already archived without one). Default verifies authentic completed
bridge/actual agent_id and verify-transition, preserves 1560–1563 canonical
bodies (COMPLETED/COMPLETED/PARTIAL/COMPLETED), Iteration1411/history/
lessons and all accounting, aligns sole STATE/NEXT at 1563, then activates
successor RE-C126 r1/G2/N3. New review baseline 1563, interval 0/3, next
1564, review by 1566. C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED
PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121
CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1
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
cycle_id: RE-C125
current_revision: 2
final_revision: 2
original_baseline: 1559
review_baseline: 1563
counted: 4/10
final_interval: 1/1
next: 1564
hard_ceiling: 10
preserved_iterations: [1560, 1561, 1562, 1563]
acceptance_met: false
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C125-r2.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C125/task-plan-r2.md}
  - {kind: reports, path: reviews/archive/RE-C125/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C125/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C125-to-RE-C126.pre-transition.json
receipt: reviews/transitions/RE-C125-to-RE-C126.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C125
reporter: one_verified_existing_@task_C125_reporter_before_1564
next_cycle:
  cycle_id: RE-C126
  type: random-range call-result targets (nap_dlg/money)
  global_milestone: G2
  N: 3
  revision: 1
  baseline_iteration: 1563
  review_baseline: 1563
  latest_review: reviews/review-RE-C125-r2.md
state_next: RE-C126 r1/G2/N3 at 0/10, review baseline 1563, interval 0/3, next 1564/by 1566
unresolved_blocker: none — tag-50 call site into manager +0x1C left open with reason (register-carried manager; needs interpreter this provenance, a future cycle method, not this outcome)
user_only_blocker: null
```
