# RE-C110 r1 review — partial static join, transform site still open

Decision: `revise_approach`; `cycle_closed:false`; `cycle_remains_open:true`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1485–1487 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Interval 3/3 spent exactly at the
checkpoint; seven ceiling starts intentionally unused. No r2 campaign split.

## Accounting and independent inspection

Original/review baseline 1484; counted 3/10 (1485, 1486, 1487). The plan's own
close criterion is met only in its partial form: one code route probed three
ways, label row anchored, transform site honestly unbound. `COMPLETED` is
refused on one ground: the named 51→47 display delta still has no function VA,
caller chain or input offsets — the join the plan required is not closed, so
accepting it as `COMPLETED` would weaken the plan's explicit
unbound-site-closes-partial rule and contradict the C109–C104 zero-mismatch bar.

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, plans, active
REPORTS/status, assignment, all three canonical bodies and evidence
`product-iteration-1485/1486/1487.json`. Committed `927731f5`/`7db585cc`/
`47557ec9` are trusted per assignment: no harness rerun, hash recompute or pin
re-verification. No product/game/debugger/research, tests/builds/formatters,
other agents or advisor sessions, staging or commits by reviewer. REPORTS
markers carry the three body_sha256/started_utc values (1485 `5e13852e…`,
1486 `b50b18e9…`, 1487 `6002e9b9…`) consistent with the evidence JSONs — no
provenance variance to reconcile. Zero product files changed in all three
starts per assignment and evidence counts (`product_files_changed:0`).
Unrelated working-tree modifications, if any, are preserved untouched and
unattributed to this cycle. `reporting:null` confirms no pending reporting
gate (C109 reporter acknowledged before 1485).

## Acceptance — probe record supported, site join partial, remainder supported

1. **SUPPORTED probe record in blocked form.** 1485's section-mapped capstone
   disassembly of `Client.dll` VA `0x1209D794` (RVA/file offset `0x9D794`,
   `.text`, prologue `55 8B EC`) records nine consecutive dword stores
   `[edx+4]`…`[edx+0x24]` (attributes, reputation, experience), then
   `[edx+0x28]`, `[edx+0x2c]`, an indexed loop `[edx+ecx*4+0x30]`, and the perk
   bitmask `[eax+0xac]`; 40 stores in the window. The reader writes the base
   sheet — no 51→47 transform there. No guessed fields.
2. **PARTIAL for the derivation-site join.** The displayed reputation 47 has a
   verified label anchor (1487: `sdb\\user_interface.sdb`, 8 641 B, label at
   0x10c inside the `… Ловкость · Внимание · Мудрость · Интеллект · Удача ·
   Очки опыта · Уровень · Опыт · Слава · Класс брони …` row, via
   `replay/pak_reader` over 45 `Data/sdb.pak` entries with `Слава` in four of
   them and the `Навыки`-in-2-entries passing positive control) and an
   explained 1486 inconclusive (raw cp1251/cp866/utf-16/koi8 scan over both
   DLLs and all sixteen `Data/*.pak` returned 0 hits with the
   `Характеристики`/`Навыки` control also 0, so the zero was correctly
   recorded as scanner-blindness to compressed SDB, not a finding). But the
   drawing function that consumes this label and applies the −4 modifier has
   no VA, no caller chain and no base-51/modifier offsets — the site itself is
   honestly unbound, and 1487's "key/value pairing still to recover" is its
   own stated next step. No product defect is established (the port carries no
   derived-sheet field, per C107), so correctly no bounded defect and no
   product correction; but the join is not closed.
3. **SUPPORTED no-product-change rule.** Zero product files changed in all
   three starts; read-only static queries plus one cp1251 decompressed search
   via the existing resolver; no pins and no observing regression due.
4. **SUPPORTED cleanup.** 1485–1487 `COMPLETED`; 1486/1487 no game process
   (`work` equals `base`); outputs under `project_root/runs/`. No persistent
   external change.
5. **SUPPORTED pins.** Standing 1454 pins referenced, none recomputed —
   correct with zero product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve the 1485 base-sheet-reader
  negative, the 1486 inconclusive-with-failed-control record, and the 1487
  label-anchor with its passing decompressed control verbatim.
- One site, one static join, one bounded decision: no fragmentation inside
  C110. Across cycles, C105–C110 is six cycles on the roster/sheet theme with
  one COMPLETED (C104 overrides) and five PARTIALs. The 1487 anchor converts
  the 1486 inconclusive into an explained scanner limit on the same record —
  that is progress on the same static route, not fragmentation. Parking the
  whole derivation search is premature: the label anchor plus the proxy-write
  shape (1485's `+0xac` perk consumer and `+0x30` table) name the exact next
  static query, and seven ceiling starts remain. A fourth identical label
  search would be fragmentation; one bounded anchored follow-up is not.
- Recurring method note: raw byte scans of packaged resources without a
  same-method positive control keep returning scanner-blindness as apparent
  negatives (1486 is the honest form: control failed, zero not a finding).
  Positive-controlled decompressed resolution (1487) is the demonstrated fix
  and must stay mandatory on the next bounded static query.
- Optimization UNMEASURED. No user-only blocker or new approval gate.
  UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled.
  Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.

## Distinct successor and handoff

Select **RE-C110 r2/G2/N3**, original baseline 1484, review baseline 1487,
three starts 1485–1487 preserved (cycle 3/10, seven remaining), new
interval 0/3, next 1488, review by 1490, hard ceiling 10. Outcome: same
static character-screen derivation-site join — from the anchored 1487 label
row and the 1485 proxy-write shape, name the draw-time derivation site
(function VA, caller chain, base-51 plus candidate-modifier input offsets)
through bounded section-mapped static queries with a positive control for
every zero-hit claim; recover the small key/value pairing producer first if
that is what blocks the text cross-reference, and record it as a producer,
not as consumer acceptance. No game launch, no input, no memory reads/writes
unless the new method genuinely requires one and the plan's boundaries are
honestly revised first. Product change only on a bounded defect with a stated
visible contract (expected: none); an unbound site after the bounded queries
closes partial with the exact reason. Grounded: 1487 leaves the label row
located and the transform site unbound, with the exact next static anchor
(`user_interface.sdb` 0x10c consumers; `[eax+0xac]`/`+0x30` proxy readers)
identified inside the same outcome — this is same-outcome approach revision,
not a replaced outcome. C109's memory negatives, C108's stability/source
join, C107's screen join, C104's override decode and the C100–C109 joins
stand as producers and are not recertified.

Verbatim r1 plan and pre-r2 REPORTS BEFORE replacement:
`reviews/archive/RE-C110/task-plan-r1.md`,
`reviews/archive/RE-C110/iteration-reports-before-r2.md`.
OPEN-cycle disposition: `reviews/archive/RE-C110/revision1-closure.json`.
Recovery: `reviews/transitions/RE-C110-r1-to-r2.pre-revision.json`.
Ready REVISION receipt LAST:
`reviews/transitions/RE-C110-r1-to-r2.json`.

Default verifies authentic completed bridge/actual agent_id, runs
verify-revision, aligns sole STATE/NEXT at 1487 (RE-C110 r1 static join
PARTIAL: reader writes base sheet at `0x1209D794` with no transform; raw
label scan inconclusive with failed control; decompressed resolver anchors
the label row at `sdb\\user_interface.sdb` 0x10c with passing control; site VA
unbound; zero product change; zero defects; seven ceiling starts unused;
r2/G2/N3 same outcome, review baseline 1487, interval 0/3, next 1488/by 1490).
Preserve 1485–1487 canonical COMPLETED bodies, Iteration1411/history/
136 lessons and all accounting. C109 CLOSED PARTIAL finalr1 at 3/10 preserved;
C108/C107/C106/C105 CLOSED PARTIAL preserved; C104 CLOSED COMPLETED; C103
CLOSED PARTIAL; C102 CLOSED COMPLETED; C101 CLOSED PARTIAL;
C100/C099/C098 CLOSED COMPLETED; C097/C096 CLOSED PARTIAL;
C095/C094/C093 CLOSED COMPLETED unchanged.
No closed-cycle verify-transition/activate/reporter; reporter inputs null;
no REPORTS reset. Reviewer does not edit STATE/status/RESULTS_RU/
implementation/tests/evidence, dispatch, activate, stage or commit.

Why not close (`close_partial/close_completed` rejected): 1487 supplied the
missing positive-controlled label anchor inside this interval and identified
the exact next static query on the same record; closing now would rename the
same static-site join to a new cycle to gain budget rather than decide the
same outcome honestly. Why not extend with the same method (`extend_budget`
rejected): the next bounded query must consume the new anchor (label-row
consumers / proxy-reader callers), not repeat 1485's reader window or 1486's
raw-scan shape — that is an approach revision on identical acceptance, which
is exactly what `revise_approach` records.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/pause/
mode/owner/input/intervention/protected roots. Only operator clears STOP;
C089 clearance is not perpetual.
