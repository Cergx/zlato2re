# RE-C113 r3 review — class bound as item, registry named; serializer unbound; close PARTIAL

Decision: `close_partial`; `cycle_closed:true`; `acceptance_met:false`;
`project_complete:false`. All NINE canonical COMPLETED starts/reports
1500–1508 remain COMPLETED. No failed/partial/interrupted/research-only/
unfinished IDs. Original baseline 1499; review baseline 1505; counted 9/10
(intervals 3+3+3). One ceiling start intentionally unused. No r4: the
remaining work is a replaced outcome (registry-anchored UID-space join),
not a same-outcome revision.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r3
plan/REPORTS/status, assignment and all nine canonical bodies, with a
spot-check of `evidence/product-iteration-1506/1507/1508.json`. Committed
producer work is trusted per assignment: no harness reruns, no
re-analysis, no hash recompute. No product/game/debugger/research,
tests/builds/formatters, other agents or advisor sessions, staging or
commits by reviewer. REPORTS markers carry the nine
body_sha256/started_utc values (1506 `e4cc234f…`, 1507 `d83c0f1f…`,
1508 `5f4f5e1d…`) consistent with the assignment facts — no provenance
variance to reconcile. Zero product files changed in all three r3 starts
per assignment and evidence counts (`product_files_changed:0`).
Unrelated working-tree modifications are preserved untouched and
unattributed to this cycle. `reporting:null` confirms no pending
reporting gate.

## Acceptance — class bound, registry named, serializer open

1. **SUPPORTED descriptor/class binding (1506).** `0x14092248` holds
   `0x1404F960` with inline name `wpn_gun` at +4; dword0 is code — the
   deleting destructor (`call 0x1404F858`, free, `ret 4`). Two xrefs, both
   constructors stamping the class object into `instance+0`
   (`0x1404F81C`, `0x1404F88F`). Constructor `0x1404F81C` sets `+0` =
   class object, `+0xa8` = −1, and zeroes `+0x54…+0x78, +0x7C, +0xBC` —
   exactly the `[obj+0x78]`/`[obj+0x7c]` pair, so the 1499 stride-20
   array is this class's entry array. Copy map at `0x1404F7BC` puts the
   count/pointer pair at serialized `+0x20`/`+0x24`, consistent with the
   1505 block layout.
2. **SUPPORTED array maintenance plus honest inconclusive (1507).**
   `0x14047438` has no `call` and no data dword equal to it: it is
   fall-through inside the class assign/copy path (free old array, set
   count, allocate `count*20` via `call [edx+4]`, zero, copy entries
   verbatim). No class-id logic lives there. The entry-class comparison
   scan (`cmp [reg+0xc], 0x41/0x81/0x44/0xb`) returns 0 — but its control
   (`cmp [reg+0xc], <any imm>`) also returns 0 across Server.dll while 19
   register-operand `cmp`s touch `[reg+0xc]`. Recorded **inconclusive**,
   not a negative.
3. **SUPPORTED item/registry semantics (1508).** Destructor chain
   `0x1404F960 → 0x1404F858`; the body stamps the class, resolves the
   resource by the UID at instance `+0xa8`
   (`mov ecx,[0x14088DFC]; push 0x104; push buf; push [edx+0xa8]; call
   [ebx+0x28]`), logs on failure and frees `[obj+0x7c]`. Strings:
   `0x1409224C` = `wpn_gun`, `0x14092260` =
   `Erasing item: Item was not found in g_pItemTechName. Resource UID =
   %i`. The class is an **item** resolved by UID from **`g_pItemTechName`**;
   the stored 47 is a property of an item instance obtained by resource UID.
4. **PARTIAL the serializer join.** The per-item property serializer VA is
   still unbound, keyed-B write offsets and input values are unexplained,
   the two exception blocks (26760, 29108) are undispositioned, and the
   class-129 51-entry is unjoined against the UID space.
5. **SUPPORTED no-product-change rule.** Zero product files changed in all
   nine starts; static reads only. No bounded defect with a stated visible
   contract was named — so no correction and no observing regression (none due).
6. **SUPPORTED bounds and pins.** Static reads only; no game launch, input,
   debugger or memory writes; run outputs under `project_root/runs/`.
   Standing 1454 pins referenced, none recomputed — correct with zero
   product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all nine verbatim —
  including the 1503 count supersession, the 1504 field-two refutation
  with two hex corrections, the 1505 grammar (129/131, 134 `wpn_gun`
  pointers), and the 1507 inconclusive-not-negative with its failed control.
- No fragmentation inside C113: one block grammar, one descriptor anchor,
  one class bind, one bounded close decision. The C107–C113 sheet theme
  keeps advancing (runtime-computed → stored-47 → delegation → byte
  layout → block grammar → single-class inventory → item-by-UID).
- Method law added: a zero-hit scan whose positive control also returns
  zero is harness/matcher non-evidence — record inconclusive, never a
  negative. Delegation law stands (do not re-scan the writer window).
- Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.
  Optimization UNMEASURED. No user-only blocker or new approval gate.
  UA-C023-ATTACH optional/dormant.

## Why close rather than extend or revise

Why not extend (`extend_budget` rejected): N=3 is spent and one start
cannot bind the serializer, disposition the exceptions, join the
class-129 51-entry and cover the keyed-record question. A 1-start
extension forces the close at 10/10 with zero margin and strands the
registry map half-done; the registry deserves a full fresh interval.

Why not revise in-cycle (`revise_approach` rejected): a same-outcome
revision preserves the outcome; here the descriptor-anchored bind is
done (class bound, item semantics recovered) and what remains — mapping
the `g_pItemTechName` UID space and joining the keyed records against
the port — is a replaced outcome with a different anchor set (registry
global `0x14088DFC`, `[ebx+0x28]` resolver, UID at `+0xa8`). The C112
close set exactly this precedent: a replaced anchor set is a distinct
successor, not a silent r4 rename.

Why `close_partial` and not `close_completed`: the serializer VA,
keyed-B write offsets/input values and entry coverage are open.

## Distinct successor and handoff

Select **RE-C114 r1/G2/N3**, original baseline 1508, review baseline
1508, zero starts, new interval 0/3, next 1509, review by 1511 (then 3/10),
hard ceiling 10. Outcome: **item-registry UID-space and keyed-record
join (registry-anchored)** — from the `g_pItemTechName` anchor map the
resource UID space, join the class-129 51-entry and the stored per-item
properties (including the 47 item property) against the port save path.
Bounded static work only: no game launch, no input, no debugger, no
memory writes. Concrete anchors carried forward (not re-derived):
descriptor `0x14092248` → deleting dtor `0x1404F960` → body `0x1404F858`;
constructors `0x1404F81C`/`0x1404F88F`; UID at instance `+0xa8`;
registry global `0x14088DFC` with `[ebx+0x28]` resolver and the
`0x14092260` Erasing string; array owner `[obj+0x78]`/`[obj+0x7c]` with
the 1507 assign/copy shape; 129/131 grammar with exceptions 26760/29108;
47-as-item-property reframing. Do not re-scan the writer window, chain
window, body-wide counts, or array-family locators. C112/C111/C110/C109/
C108/C107/C104 joins stand as producers and are not recertified.
Milestone after either r1 outcome: UID space mapped → keyed-record/port
join as successor-cycle input; registry unbound → honest PARTIAL close
and default selects the next G2 spine slice from STATE.

Verbatim final r3 plan and all nine reports BEFORE replacement:
`reviews/archive/RE-C113/task-plan-r3.md`,
`reviews/archive/RE-C113/iteration-reports.md`.
Genuine-cycle disposition: `reviews/archive/RE-C113/closure.json`.
Recovery: `reviews/transitions/RE-C113-to-RE-C114.pre-transition.json`.
Ready genuine-cycle receipt LAST:
`reviews/transitions/RE-C113-to-RE-C114.json`.
Closed-cycle reporter input: `reviews/archive/RE-C113/reporter-inputs.json`.

Default verifies authentic completed bridge/actual agent_id, runs
verify-transition, aligns sole STATE/NEXT at 1508 (RE-C113 r3 static join
PARTIAL: 1506 descriptor bound to constructors with the 1499 array join
and copy map; 1507 array-maintenance characterization with the
entry-class scan honestly inconclusive; 1508 item-by-UID semantics from
the destructor chain with the `g_pItemTechName` registry and Erasing
string; serializer VA, keyed-B offsets/inputs, exceptions and the
class-129 51-entry open; zero product change; zero defects; one ceiling
start unused; RE-C114 r1/G2/N3 registry-anchored UID-space join, review
baseline 1508, interval 0/3, next 1509/by 1511). Preserve 1500–1508
canonical COMPLETED bodies, Iteration1411/history/136 lessons and all
accounting. C112 CLOSED PARTIAL finalr3 preserved; C111 PARTIAL finalr1;
C110 PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED;
C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED;
C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged. After verified
transition activation, ONE verified existing @task C113 reporter with
fresh parent-clock UTC/unique complete result/ack BEFORE 1509. Reviewer
does not edit STATE/status/RESULTS_RU/implementation/tests/evidence,
dispatch, activate, stage or commit.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/
pause/mode/owner/input/intervention/protected roots. Only operator clears
STOP; C089 clearance is not perpetual.
