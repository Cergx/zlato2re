# RE-C113 r2 review — block grammar closed, serializer unbound; revise approach (descriptor-anchored)

Decision: `revise_approach`; `cycle_closed:false`; `acceptance_met:false`;
`project_complete:false`. All SIX canonical COMPLETED starts/reports
1500–1505 remain COMPLETED. No failed/partial/interrupted/research-only/
unfinished IDs. Original baseline 1499; review baseline 1505; counted 6/10
(intervals 1500..1505). New interval 0/3, next 1506, review by 1508 (then
9/10), hard ceiling 10. No cycle close, no REPORTS reset, no reporter.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active
r2 plan/REPORTS/status, assignment and all six canonical bodies. Committed
r2 producer work is trusted per assignment: no harness reruns, no
re-analysis, no hash recompute. No product/game/debugger/research,
tests/builds/formatters, other agents or advisor sessions, staging or commits
by reviewer. REPORTS markers carry the six body_sha256/started_utc values
(1500 `411b8a07…`, 1501 `036d21e0…`, 1502 `5db01d89…`, 1503 `3ae1ad98…`,
1504 `b286b59f…`, 1505 `2fd76d95…`) consistent with the assignment facts —
no provenance variance to reconcile. Zero product files changed in all three
r2 starts per assignment. Unrelated working-tree modifications are preserved
untouched and unattributed to this cycle. `reporting:null` confirms no
pending reporting gate.

## Acceptance — grammar closed, serializer join open

1. **SUPPORTED byte-aligned interior (1503).** 227 headers under a byte-aligned
   scan (dword-aligned found 131 — the 1500 alignment trap recurs); all nine
   entry runs sit at header+20 (e.g. `(10251,1,100,0,0)` at 31637, 1 mod 4);
   only 26 of 227 headers are followed by an entry list, the rest lead into
   item-like numeric payloads.
2. **SUPPORTED field-two refutation + descriptor tail (1504).** Field two is
   not an entry count (25 of 26 blocks hold 1 while entry counts run 1..9).
   Tails point at named descriptors. Two 1495 hex conversions corrected:
   336142920 = **0x14092248**, 490994320 = **0x1D43FA90**.
3. **SUPPORTED single-class inventory (1505).** 134 descriptor pointers in the
   hero body all resolve to one name — `0x14092248` holds `0x1404F960`, inline
   name at +4 = **`wpn_gun`**. Grammar `header(20) + 1 dword at +20 +
   k × 20-byte entries + name pointer at 24+20k` holds for **129 of 131**
   blocks (exceptions 26760, 29108 recorded). Distribution k=0:108, k=1:6,
   k=2:11, k=3:2, k=6:2. The aligned array is a single-class item inventory;
   `10246`/`10247` are instance ids. The 20-byte entry lists (classes
   11/65/68/129) are per-item properties inside an item block — the
   reputation entry `(-1,47,20,65)` sits inside one item's list.
4. **PARTIAL the serializer join.** The class-65 serializer VA is still
   unbound, the keyed-record question is not joined against the port save
   path, and no bounded defect with a stated visible contract was named — so
   no product change (correct) and no observing regression (none due). The r2
   acceptance items 1–3 (interior record, serializer record, entry coverage)
   resolve as: interior SUPPORTED, serializer open, coverage reframed
   (47 is an item property, not a hero stat table).
5. **SUPPORTED bounds.** Static reads only; no game launch, input, debugger
   or memory writes; run outputs under `project_root/runs/`. Owner ids appear
   nowhere outside BT_HERO. Standing 1454 pins referenced, none recomputed —
   correct with zero product change. Optimization UNMEASURED.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve the 1503 count supersession,
  the 1504 field-two refutation with the two hex corrections, and the 1505
  grammar with the 129/131 pass rate and the `wpn_gun` identity verbatim.
- Count note (not a correction): 1503 reports 227 byte-aligned headers while
  1505 reports the grammar over 131 blocks with 134 name pointers. Both are
  preserved as stated — the 131 is the aligned-array subset the grammar was
  verified against, not a second header census. Do not re-derive either count
  here; r3 works from the descriptor anchor, not a re-scan.
- No fragmentation inside C113: one block grammar, three dependent r2
  corrections, one bounded decision. The C107–C113 sheet theme keeps advancing
  (runtime-computed → stored-47 → delegation → byte layout → block grammar →
  single-class inventory). Method law stands: dword-stride scans miss members
  in non-4-aligned bodies; delegation law stands (41 indirect calls — do not
  re-scan the writer window for emission).
- Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim. No user-only
  blocker or new approval gate. UA-C023-ATTACH optional/dormant.

## Why revise rather than extend or close

Why not `extend_budget`: the r2 block-interior-first method is done — the
interior is mapped, the grammar is closed (129/131), the class is named.
Continuing the same method re-scans archived producers (body-wide
enumeration/grammar/header shapes) with no new anchor.

Why not close: the outcome (bind the per-item property serializer, join the
keyed-record question) is neither achieved nor invalidated — four ceiling
starts remain and the route is viable with a sharper anchor (the `0x14092248`
registration record). Closing now fragments the sheet theme for no reason.

Why `revise_approach`: same outcome, changed method — descriptor-anchored.
The concrete next anchor is the **`wpn_gun` descriptor's static registration
record** (`0x14092248` → `0x1404F960` + inline name at Server.dll raw
549,448): resolve its type/vtable, then bind the per-item property serializer
and join the keyed-record question. Bounded sub-steps inside that anchor
(not separate campaigns): the two exception blocks (26760, 29108), the
class-129 entry holding 51, and the class-65/129 property semantics as the
consumer of the serializer bind.

## Distinct successor revision and handoff

Select **RE-C113 r3/G2/N3**, original baseline 1499, review baseline 1505,
counted 6/10, new interval 0/3, next 1506, review by 1508 (then 9/10), hard
ceiling 10. Outcome: **class-65 serializer and array-family join
(descriptor-anchored)** — from the `0x14092248` registration record bind the
per-item property serializer and join the keyed-record question against the
port save path. Bounded static work only: no game launch, no input, no
debugger, no memory writes. Anchors carried forward (not re-derived): 227
byte-aligned headers with header+20 adjacency; field-two refutation; 129/131
grammar with k-distribution and two named exceptions; 134 `wpn_gun` pointers;
`10246`/`10247` as instance ids; 47 as per-item property; class-129 51-entry;
the six stride-20 sites with the `0x14047438` allocation shape and the
`0x14058032` different-layout guard; writer delegation proof (do not re-scan
it). C112/C111/C110/C109/C108/C107/C104 joins stand as producers and are not
recertified.

Verbatim superseded r2 plan and pre-revision reports:
`reviews/archive/RE-C113/task-plan-r2.md`,
`reviews/archive/RE-C113/iteration-reports-before-r3.md`.
Same-cycle disposition: `reviews/archive/RE-C113/revision2-closure.json`.
Recovery: `reviews/transitions/RE-C113-r2-to-r3.pre-revision.json`.
Ready REVISION receipt LAST:
`reviews/transitions/RE-C113-r2-to-r3.json`.

Default verifies authentic completed bridge/actual agent_id, runs
verify-revision, aligns sole STATE/NEXT at 1505 (RE-C113 r2 static layout
PARTIAL: 1503 227 headers with header+20 adjacency and 26/227 entry-list
minority, 1504 field-two refutation with `wpn_gun` tail and two hex
corrections, 1505 129/131 grammar with single-class `wpn_gun` inventory so 47
is a per-item property; serializer VA, class/key/field-two meanings
unexplained except as reframed; zero product change; zero defects; RE-C113
r3/G2/N3 descriptor-anchored, review baseline 1505, interval 0/3, next
1506/by 1508). Preserve 1500–1505 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting. C112 CLOSED PARTIAL
finalr3 preserved; C111 PARTIAL finalr1; C110 PARTIAL finalr2;
C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102
COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED; C097/C096 PARTIAL;
C095/C094/C093 COMPLETED unchanged. After verified revision, NO
closed-cycle activate, REPORTS reset or reporter. Reviewer does not edit
STATE/status/RESULTS_RU/product/evidence, dispatch, activate, stage or commit.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/pause/
mode/owner/input/intervention/protected roots. Only operator clears STOP;
C089 clearance is not perpetual.
