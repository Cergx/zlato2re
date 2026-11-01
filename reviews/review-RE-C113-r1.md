# RE-C113 r1 review — body layout corrected twice, serializer unbound; revise approach (block-interior-first)

Decision: `revise_approach`; `cycle_closed:false`; `acceptance_met:false`;
`project_complete:false`. All THREE canonical COMPLETED starts/reports
1500–1502 remain COMPLETED. No failed/partial/interrupted/research-only/
unfinished IDs. Original baseline 1499; review baseline 1502; counted 3/10
(intervals 1500..1502). New interval 0/3, next 1503, review by 1505 (then
6/10). No cycle close, no REPORTS reset, no reporter.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active
r1 plan/REPORTS/status, assignment and all three canonical bodies. Committed
r1 producer work is trusted per assignment: no harness reruns, no
re-analysis, no hash recompute. No product/game/debugger/research,
tests/builds/formatters, other agents or advisor sessions, staging or commits
by reviewer. REPORTS markers carry the three body_sha256/started_utc values
(1500 `411b8a07…`, 1501 `036d21e0…`, 1502 `5db01d89…`) consistent with the
assignment facts — no provenance variance to reconcile. Zero product files
changed in all three starts per assignment. Unrelated working-tree
modifications are preserved untouched and unattributed to this cycle.
`reporting:null` confirms no pending reporting gate.

## Acceptance — corrected layout, unbound serializer

1. **SUPPORTED byte-aligned correction.** 1500 proves the BT_HERO body starts
   at payload 859,915 (not 4-aligned) with variable-length structures, so the
   dword-grid counts in 1493/1495 were wrong. Byte-offset scanning finds
   **21** class-65 records in slot1, and 47 occurs twice with different keys
   (`(27280,47,25)`, `(31757,47,20)`) — the key field is not a unique
   per-value lookup and "Слава is entry 25" does not hold.
2. **SUPPORTED entry grammar.** 1501 derives `[id][value][key][class][0]`
   (20 bytes, class 1..512, tail 0), nine blocks with classes 11/65/68/129;
   displayed 47 is `(-1,47,20,class 65)` while sheet 51 is a **class-129**
   entry — distinct entries of one grammar, so no "51→47 transform" exists.
3. **SUPPORTED 196-byte block framing.** 1502 proves the 1501 "owner header"
   bytes are the start of 196-byte object blocks
   `[object_id][count-ish][100][0][0]`: 131 headers, exact 196-byte spacing in
   107 of 130 gaps, ids 10246 (124) and 10247 (7), count-like field two —
   except the first header's 64,846, flagged unexplained. Entry lists live
   **inside** the blocks; 1501's framing was one level too low.
4. **PARTIAL the serializer join.** The class-65 serializer VA is still
   unbound, the keyed-record question is not joined against the port save
   path, and no bounded defect with a visible contract was named — so no
   product change (correct) and no observing regression (none due). The r1
   acceptance items 1–3 are open.
5. **SUPPORTED bounds.** Static reads only; no game launch, input, debugger
   or memory writes; run outputs under `project_root/runs/`. Owner ids appear
   nowhere outside BT_HERO. Standing 1454 pins referenced, none recomputed —
   correct with zero product change. Optimization UNMEASURED.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve the 1500 count supersession,
  the 1501 grammar and the 1502 block framing verbatim.
- Scope note: 1500–1502 re-enumerated the save body despite r1's "do not
  re-enumerate the body here" bound. Accept it as a producer correction, not
  a violation to punish: it exposed a real alignment error (non-4-aligned
  body origin) that silently dropped members, and each start superseded the
  prior framing rather than re-searching it. R2 re-scopes the bound to the
  new block-interior anchor instead of re-widening it.
- No fragmentation inside C113: one layout question, three dependent
  corrections, one bounded decision. The C107–C113 sheet theme keeps advancing
  its route (runtime-computed → stored-47 → delegation → byte layout).
- Method law added: dword-stride scans miss members in non-4-aligned bodies;
  byte-offset scanning with the `[dword -1][class][0]` predicate is the
  validated shape here. Delegation law stands (41 indirect calls, no stride
  arithmetic — do not re-scan the writer window for emission).
- Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim. No user-only
  blocker or new approval gate. UA-C023-ATTACH optional/dormant.

## Why revise rather than extend or close

Why not extend (`extend_budget` rejected): the r1 method —
vtable-behind-writer → `[obj+0x78]`/`[obj+0x7c]` owner at `0x14047438` →
join — was not executed; the interval instead corrected the save-side layout
twice (records → grammar → 196-byte blocks). Continuing the same method
ignores the new anchor set (block headers, interior offsets, the 64,846
flag, the class-129 51-entry).

Why not close: the outcome (bind the class-65 serializer, join the
keyed-record question) is neither achieved nor invalidated — seven ceiling
starts remain and the route is viable with sharper anchors. Closing now
would fragment the sheet theme for no reason.

Why `revise_approach`: same outcome, changed method — block-interior-first.
The concrete next anchor is the **block's internal layout above the entry
list**: for the worked 31657 stream (owner 10251), locate the enclosing
196-byte header, measure the entry-list offset/count inside the block, test
field two against the interior (72 headers hold 1, 24 hold 50 — compare with
actual interior runs), and disposition the 64,846 header. Bounded sub-steps:
join the class-129 entry holding 51, decode the second header field. Vtable
resolution follows the block map — deferred, not dropped.

## Distinct successor revision and handoff

Select **RE-C113 r2/G2/N3**, original baseline 1499, review baseline 1502,
counted 3/10, new interval 0/3, next 1503, review by 1505 (then 6/10), hard
ceiling 10. Outcome: **class-65 serializer and array-family join
(block-interior-first)** — map the 196-byte block interior, then bind the
serializer and join the keyed-record question against the port save path.
Bounded static work only: no game launch, no input, no debugger, no memory
writes. Anchors carried forward (not re-derived): 21 byte-aligned class-65
records; entry grammar `[id][value][key][class][0]`; 131 block headers with
dominant 196-byte stride, ids 10246/10247, count-like field two with the
64,846 flag; class-129 51-entry vs class-65 47-entry; the six stride-20 sites
with the `0x14047438` allocation shape and the `0x14058032`
different-layout guard; writer delegation proof (do not re-scan it).
C112/C111/C110/C109/C108/C107/C104 joins stand as producers and are not
recertified.

Verbatim superseded r1 plan and pre-revision reports:
`reviews/archive/RE-C113/task-plan-r1.md`,
`reviews/archive/RE-C113/iteration-reports-before-r2.md`.
Same-cycle disposition: `reviews/archive/RE-C113/revision1-closure.json`.
Recovery: `reviews/transitions/RE-C113-r1-to-r2.pre-revision.json`.
Ready REVISION receipt LAST:
`reviews/transitions/RE-C113-r1-to-r2.json`.

Default verifies authentic completed bridge/actual agent_id, runs
verify-revision, aligns sole STATE/NEXT at 1502 (RE-C113 r1 static layout
PARTIAL: 1500 byte-aligned correction with 21 records and 47 under two keys,
1501 entry grammar with 51 as class-129 so no 51→47 transform, 1502 196-byte
blocks containing the entry lists with the 64,846 flag; serializer VA,
class/key/field-two meanings unexplained; zero product change; zero defects;
RE-C113 r2/G2/N3 block-interior-first, review baseline 1502, interval 0/3,
next 1503/by 1505). Preserve 1500–1502 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting. C112 CLOSED PARTIAL
finalr3 preserved; C111 PARTIAL finalr1; C110 PARTIAL finalr2;
C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102
COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED; C097/C096 PARTIAL;
C095/C094/C093 COMPLETED unchanged. After verified revision, NO
closed-cycle activate, REPORTS reset or reporter. Reviewer does not edit
STATE/status/RESULTS_RU/implementation/tests/evidence, dispatch, activate,
stage or commit.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/pause/
mode/owner/input/intervention/protected roots. Only operator clears STOP;
C089 clearance is not perpetual.
