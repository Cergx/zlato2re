# RE-C112 r1 review — modifier add absent on reader path; keyed record family stored; writer behind vtable

Decision: `revise_approach`; `cycle_closed:false`; `cycle_remains_open:true`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1492–1494 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Interval 3/3 spent exactly at the
checkpoint; seven ceiling starts intentionally unused. No r2 campaign split.

## Accounting and independent inspection

Original/review baseline 1491; counted 3/10 (1492, 1493, 1494). The plan's own
close criterion is met only in its partial form: the downstream chain was
joined three ways, the modifier add is honestly absent on the reader path,
and the displayed 47 is proven stored — but the per-tag vtable target that
writes the keyed type-65 record is still unbound, so the input join the plan
required is not closed. Accepting it as `COMPLETED` would weaken the plan's
explicit unbound-remainder rule and contradict the C109–C104 zero-mismatch bar.

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, plans, active
REPORTS/status, assignment, all three canonical bodies and evidence
`product-iteration-1492/1493/1494.json`. Committed `005b24e6`/`c507f250`/
`ab85fe3d` are trusted per assignment: no harness rerun, hash recompute or pin
re-verification. No product/game/debugger/research, tests/builds/formatters,
other agents or advisor sessions, staging or commits by reviewer. REPORTS
markers carry the three body_sha256/started_utc values (1492 `4a138260…`,
1493 `f02b4ad6…`, 1494 `824dd4d4…`) consistent with the evidence JSONs — no
provenance variance to reconcile. Zero product files changed in all three
starts per assignment and evidence counts (`product_files_changed:0`).
Unrelated working-tree modifications, if any, are preserved untouched and
unattributed to this cycle. `reporting:null` confirms no pending reporting
gate (C111 reporter acknowledged before 1492).

## Acceptance — probe record supported, input join partial, remainder supported

1. **SUPPORTED bounded static join in blocked form.** 1492 disassembles both
   downstream sites (`0x12040CF4` is an 8-case command dispatcher over jump
   table `0x121262D0`; `0x12047C4C` is `mov [ecx+0x98],eax; ret 4`, the
   id-keyed registry key setter beside one-instruction getters) and runs
   full-binary scans with section-mapped decoding (388,301 instructions):
   only 4 register-based float ops touch sheet offsets, all inside x87
   formatting blocks; 40 integer candidates near the 219 `[reg+0xac]` refs
   are unrelated arithmetic. The matcher fires on the same displacement set
   (30 stack-relative float hits), so the near-zero is measured, not scanner
   blindness. No modifier add exists on the reader path. Honest limit: the
   two float sites' callers were not walked, so "not on the reader path" is
   context-bounded, not xref-closed.
2. **SUPPORTED stored-47 correction.** 1493 proves framing exact
   (`859903 + 12 + 51359 = 911274`) with base sheet
   `[8,11,20,13,9,7,11,51,19389,13,91]` at body offset 12, and an exhaustive
   4-byte scan finds the `[-1,A,B,65,0]` family: slot1 nine records
   (A = 29/42/47/44/28/27/11/11/0), slot2 four, slot3 one. The displayed 47
   is stored at body 27,280 (`[-1,47,25,65,0]`) while the sheet dword +0x28
   holds 51 — the earlier "no save stores 47" was root-scoped. The family is
   keyed (B), not stat-indexed: neither the six deltas nor four of six
   derived values appear. The open question is now the record **writer**, not
   a draw-time computation.
3. **SUPPORTED writer anchors plus method correction.** 1494 locates the tag
   table `0x1408FF64` (`BT_CRN`/`BT_INFO`/`BT_VARS`/`BT_HOST`), strings
   `BT_VARS` `0x1408FF7C` / `BT_HERO` `0x1408FFAC`, and five true-boundary
   xrefs (`0x14031C52` table; `0x14031D32`/`0x14032466` BT_VARS;
   `0x14031DBA`/`0x140324CC` BT_HERO). Both BT_HERO sites are chunk
   dispatchers handing the tag to a per-tag vtable call `[ebx+4]` on
   `[eax+0x28]` (lookup `0x14027F7C`, bit test over `+0x2568`/`+0x256c`).
   `prev_insn_end_ok` returns False at all five sites although all are
   linear-sweep instruction starts — it must not grade Server.dll alignment.
   i386 (`0x14C`) confirms 1492's 32-bit decode stands.
4. **SUPPORTED no-product-change rule.** Zero product files changed in all
   three starts; read-only static queries and save-body scans only. No pins
   and no observing regression due.
5. **SUPPORTED pins.** Standing 1454 pins referenced, none recomputed —
   correct with zero product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve the 1492 chain negative, the
  1493 stored-47 record verbatim, and the 1494 xref table plus method
  correction verbatim.
- One chain, one static join, one bounded decision: no fragmentation inside
  C112. Across cycles, C107–C112 is six cycles on the sheet theme with one
  COMPLETED (C104) and five PARTIALs — but 1493's stored-47 correction
  overturns C107/C108's "computed at runtime" reading and 1494 names the
  exact next static anchor (the two BT_HERO dispatcher sites), so this
  interval advanced the same route rather than re-searching it. Resolving
  one vtable target is the cheapest possible next step; parking now would
  abandon a located writer one hop away.
- Recurring method note: `prev_insn_end_ok`-style helper grading must never
  override linear-sweep membership on Server.dll — every future static query
  on that module needs a positive control at a known instruction start.
- Optimization UNMEASURED. No user-only blocker or new approval gate.
  UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled.
  Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.

## Distinct successor and handoff

Select **RE-C112 r2/G2/N3**, original baseline 1491, review baseline 1494,
three starts 1492–1494 preserved (cycle 3/10, seven remaining), new
interval 0/3, next 1495, review by 1497, hard ceiling 10. Outcome: same
static downstream-chain input join — from the anchored 1494 dispatcher
sites, resolve the per-tag vtable target behind `[ebx+4]` on `[eax+0x28]`
(the `0x14031DBA` / `0x140324CC` call chain through lookup `0x14027F7C`)
and locate the type-65 record writer (function VA, keyed-B write offsets,
input values), through bounded section-mapped static queries with a positive
control for every zero-hit claim; recover the small vtable-object producer
first if that is what blocks target resolution, and record it as a
producer, not as consumer acceptance. No game launch, no input, no debugger,
no memory reads/writes unless the new method genuinely requires one and the
plan's boundaries are honestly revised first. Product change only on a
bounded defect with a stated visible contract (expected: none); an unbound
writer after the bounded queries closes partial with the exact reason.
Grounded: 1494 leaves the writer one vtable hop behind two named dispatcher
sites, with the exact next static anchor identified inside the same
outcome — this is same-outcome approach revision, not a replaced outcome.
C111's harness negatives, C110's reader/caller/census/label map, C109's
memory negatives, C108's stability/source join, C107's screen join, C104's
override decode and the C100–C111 joins stand as producers and are not
recertified.

Verbatim r1 plan and pre-r2 REPORTS BEFORE replacement:
`reviews/archive/RE-C112/task-plan-r1.md`,
`reviews/archive/RE-C112/iteration-reports-before-r2.md`.
OPEN-cycle disposition: `reviews/archive/RE-C112/revision1-closure.json`.
Recovery: `reviews/transitions/RE-C112-r1-to-r2.pre-revision.json`.
Ready REVISION receipt LAST:
`reviews/transitions/RE-C112-r1-to-r2.json`.

Default verifies authentic completed bridge/actual agent_id, runs
verify-revision, aligns sole STATE/NEXT at 1494 (RE-C112 r1 static join
PARTIAL: chain sites are a dispatcher and a key setter with no modifier add
on the reader path; displayed 47 stored as keyed type-65 record at BT_HERO
body 27,280; tag table and five xrefs located with method correction;
writer behind the per-tag vtable dispatch; zero product change; zero defects;
seven ceiling starts unused; r2/G2/N3 same outcome, review baseline 1494,
interval 0/3, next 1495/by 1497). Preserve 1492–1494 canonical COMPLETED
bodies, Iteration1411/history/136 lessons and all accounting. C111 CLOSED
PARTIAL finalr1 preserved; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/
C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL;
C100/C099/C098 COMPLETED; C097/C096 PARTIAL; C095/C094/C093 COMPLETED
unchanged. No closed-cycle verify-transition/activate/reporter; reporter
inputs null; no REPORTS reset. Reviewer does not edit STATE/status/
RESULTS_RU/implementation/tests/evidence, dispatch, activate, stage or commit.

Why not close (`close_partial/close_completed` rejected): 1494 named the
exact next static query (the vtable target behind two located dispatcher
sites) inside this interval; closing now would rename the same
downstream-chain input join to a new cycle to gain budget rather than decide
the same outcome honestly. Why not extend with the same method
(`extend_budget` rejected): the next bounded query must consume the new
dispatcher anchors (vtable-target resolution and record-writer location),
not repeat 1492's chain-window scan or 1493's body-enumeration shape — that
is an approach revision on identical acceptance, which is exactly what
`revise_approach` records.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/pause/
mode/owner/input/intervention/protected roots. Only operator clears STOP;
C089 clearance is not perpetual.
