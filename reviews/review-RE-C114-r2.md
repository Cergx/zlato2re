# RE-C114 r2 review — content layer decoded, registry join open; close PARTIAL

Decision: `close_partial`; `cycle_closed:true`; `acceptance_met:false`;
`project_complete:false`. All SIX canonical COMPLETED starts/reports
1509–1514 remain COMPLETED. No failed/partial/interrupted/research-only/
unfinished IDs. Original baseline 1508; final review baseline 1514; counted
6/10 (intervals 3+3). Four ceiling starts intentionally unused. No r3: the
remaining work is a replaced outcome (content-table-anchored consumption),
not a same-outcome revision.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r2
plan/REPORTS/status, assignment and all six canonical bodies, with a
spot-check of `evidence/product-iteration-1512/1513/1514.json`. Committed
producer work is trusted per assignment: no harness reruns, no
re-analysis, no hash recompute. No product/game/debugger/research,
tests/builds/formatters, other agents or advisor sessions, staging or
commits by reviewer. REPORTS markers carry the six
body_sha256/started_utc values (1512 `5cc14151…`, 1513 `25f61711…`,
1514 `8b3479a0…`) consistent with the assignment facts — no provenance
variance to reconcile. Zero product files changed in all three r2 starts
per assignment and evidence (`product_files_changed:0` in 1512/1513/1514).
Unrelated working-tree modifications are preserved untouched and
unattributed to this cycle. `reporting:null` confirms no pending
reporting gate.

## Acceptance — content decoded, registry anchors carried, serializer open

1. **SUPPORTED registry/UID-space join (1509/1510/1511).** `0x1405CBF0` is an
   SEH-framed service initializer: arg 1 into file/stream service
   `0x140891BC`, then 14 more globals from the init struct in `ecx`,
   including `0x14088DFC` — the object the `wpn_gun` destructor calls slot
   `+0x28` on to resolve a resource UID. Same service object feeds the save
   writer and the UID registry. No direct `call 0x1405CBF0` in the linear
   sweep — recorded unresolved, not assumed. `Data/items.pak` holds 3,786
   members; 1,848 are `items\data\<uid>.itm` with UIDs 0..1847 dense, so
   instance `+0xa8` indexes a complete 0-based table. Sample UID 100 (152 B)
   is a resource definition with model/texture paths, not gameplay stats.
   All 1,848 members searched for `wpn_gun`: 0 hits — tech names are
   code-side (descriptor string at `0x1409224C`).
   `sdb\items\tech_names.sdb` (39,076 B) and `lit_names.sdb` (58,608 B)
   decode as `[u32 uid][u32 len][len bytes XOR 0xAA]`, 1,848 entries each,
   UIDs 0..1847 — exactly the resource space. Samples: 1 →
   `BRL_1_01_2` / «Простой каменный браслет», 50 → `BRL_1_08_2` /
   «Сложный платиновый браслет». Block header field two is an item UID:
   observed values 1/50/2/3/20/6/5/10/25 all resolve to bracelet entries.
   One header carries 64,846 — out of range, recorded as an exception. Hero
   body block array is a bracelet inventory; `wpn_gun` is the generic item
   class, not a weapon type.
2. **SUPPORTED 47/51 reframing (1512).** 227 blocks parsed (byte-aligned
   headers, entries walked from header+20 while entry-shaped). Two blocks
   carry the values of interest, and both are the **same item type**:
   block 27200 (item 10247, uid 1, `BRL_1_01_2`, entries `(6, 51, 3, class
   129)` and `(-1, 47, 25, class 65)`); block 31637 (item 10251, uid 1,
   `(-1, 47, 20, class 65)`). The class-65 key-20 entries across instances
   hold 42/43/44/46/47 — a range consistent with a per-instance item
   property. 1501/1505 read the stored 47 as the displayed hero reputation.
   Both 47 and 51 are **properties of bracelet instances**, with different
   classes (129 vs 65) and keys (3 vs 25/20). The fact that 47 is stored
   outside the hero root record stands; the **identification with the
   character-screen reputation does not**. Consequence: the character-screen
   47 and the stored 47 share a value but not a source. The C107/C108
   puzzle is re-framed — the item entry is explained, the screen value is
   not.
3. **SUPPORTED property-entry census (1513).** 227 declared blocks, but only
   **26** carry an entry list (matching 1503), and those belong to **two**
   item types: uid 1 (`BRL_1_01_2`, 65 ×48, 129 ×11, 68 ×2, 11 ×2) and uid
   4 (`BRL_1_01_2_3`, 65 ×1). The (class, key) space is **29 distinct
   pairs**: class 65 dominates (58 of 64) with small ranges at keys
   2/20/1/25/5/29/40/3; class 129 is rare (11) and carries the single large
   51 at key 3; class 11 appears only at key 9 with the constant 1125.
   Singletons: `(129, −35)`, `(129, 18)`, `(65, −10)`, `(65, 6)`. Keys
   include negative values (−35, −10), so they are signed identifiers, not
   array indices.
4. **SUPPORTED content-layer decode with recorded correction (1514).**
   **45 of 45** tables parse, **0 unparsed**, **21,518** records, both
   `[u32 uid][u32 len][len bytes]`: plaintext (ASCII magic `SDB `, records
   at offset **4**, cp1251, 27 tables) and XOR **0xAA** (no magic, offset 0,
   18 tables). Largest: dialogsphrases 12022, item
   descriptions/lit/tech 1848 each, single_quest lit+tech 555 each,
   user_interface 310, recipe_smith 284. An earlier pass in this iteration
   used record offsets 8/12 and reported 28 tables as unparseable. The
   control (trying all 256 XOR keys, which found none) showed the failure
   was an **offset error**, not a different format: the magic-bearing tables
   are plaintext with records starting at offset **4**. Examples:
   `sdb\hero.sdb` uid 0 = «Сломана Левая Нога»; `body_parts_lit.sdb` uid 0
   = «голова»; `cities_lit.sdb` uid 0 = «Хварунг».
5. **PARTIAL the registry-anchored acceptance.** The code-side UID-to-class
   table is unbound; the 64,846 exception is undispositioned; the per-item
   property serializer VA is unbound; the keyed-record/port-save join
   (stored base 51, stored per-item properties including the 47 item
   property and the class-129 51-entry) is open.
6. **SUPPORTED no-product-change rule.** Zero product files changed in all
   six starts; static reads only. No bounded defect with a stated visible
   contract — no correction, none due.
7. **SUPPORTED bounds and pins.** Static reads only; no game launch, input,
   debugger or memory writes; run outputs under `project_root/runs/`.
   Standing 1454 pins referenced, none recomputed — correct with zero
   product change. No new observer framework. Optimization UNMEASURED.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all six verbatim —
  including the 1512 reputation-identification withdrawal and the 1514
  offset-8/12 correction with its all-256-key control.
- No fragmentation inside C114: one registry, one UID-space map, one
  property census, one bounded content-layer decode in the same outcome.
  The C107–C114 sheet theme advances (runtime-computed → stored-47 →
  delegation → byte layout → single-class inventory → item-by-UID →
  named bracelet inventory → item-property reframing → content-readable).
- Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.
  Optimization UNMEASURED. No user-only blocker or new approval gate.
- Method law kept: a zero-hit scan whose positive control also returns
  zero is harness/matcher non-evidence (C113 r3); an offset error is
  distinguished from a format difference by the all-key control (1514).

## Why close rather than extend or revise

Why not extend (`extend_budget` rejected): 4 starts cannot bind the
code-side UID→class table, disposition the 64,846 exception, bind the
per-item serializer VA and close the keyed-record join while also
consuming the newly decoded 12,022-phrase/A318-label content layer. A
1-start extension forces the close at 10/10 with zero margin and strands
the content half-used; the content deserves a full fresh interval under
its own anchor.

Why not `revise_approach` in-cycle (rejected): a same-outcome revision
preserves the outcome; here the registry-anchored UID-space map is done
(service initializer, dense UID space, both name tables, bracelet join)
and what remains splits two ways — the unbound registry tail
(UID→class, 64,846, serializer, keyed-record join) and the decoded
content layer awaiting consumption (dialogsphrases/user_interface). The
C113 close set exactly this precedent: a replaced anchor set (content
tables, not the `g_pItemTechName` registry) is a distinct successor, not
a silent r3 rename.

Why `close_partial` and not `close_completed`: the code-side UID-to-class
table, the 64,846 exception, the serializer VA and the
keyed-B/port-save join are open.

## Distinct successor and handoff

Select **RE-C115 r1/G2/N3**, original baseline 1514, review baseline 1514,
zero starts, new interval 0/3, next 1515, review by 1517 (then 3/10),
hard ceiling 10. Outcome: **content-layer consumption
(dialogue/UI-anchored)** — from the 1514-decoded sdb layer (dialogsphrases
12,022 phrases, user_interface 310 labels, item lit/descriptions) drive one
bounded consumer (a dialogue-phrase or UI-label join against the port)
with a stated visible contract, then re-attempt the registry-anchored
serializer only if that consumer needs it. Bounded static work only: no
game launch, no input, no debugger, no memory writes. Concrete anchors
carried forward (not re-derived): plaintext `SDB `-magic offset-4 vs
XOR-0xAA offset-0 split with the all-256-key control; the 47/51
item-property reframing (uid 1 `BRL_1_01_2`, classes 129 vs 65, keys 3 vs
25/20); the 26/227-block two-item-type census with 29 signed (class,key)
pairs; initializer `0x1405CBF0` → `0x14088DFC`/`0x140891BC`;
`[ebx+0x28]` resolver with the `push 0x104` buffer shape. Do not re-scan
the writer window, chain window, body-wide counts, or array-family
locators. C113/C112/C111/C110/C109/C108/C107/C104 joins stand as producers
and are not recertified. Milestone after either r1 outcome: a content
consumer joined against the port, or honest PARTIAL close with the exact
anchor-scoped blocker and default selects the next G2 spine slice from
STATE.

Verbatim final r2 plan and all six reports BEFORE replacement:
`reviews/archive/RE-C114/task-plan-r2.md`,
`reviews/archive/RE-C114/iteration-reports.md`.
Genuine-cycle disposition: `reviews/archive/RE-C114/closure.json`.
Recovery: `reviews/transitions/RE-C114-to-RE-C115.pre-transition.json`.
Ready genuine-cycle receipt LAST:
`reviews/transitions/RE-C114-to-RE-C115.json`.
Closed-cycle reporter input: `reviews/archive/RE-C114/reporter-inputs.json`.

Default verifies authentic completed bridge/actual agent_id, runs
verify-transition, aligns sole STATE/NEXT at 1514 (RE-C114 r2 static join
PARTIAL: 1509 initializer mapping file service `0x140891BC` and registry
object `0x14088DFC`; 1510 dense UID space 0..1847 with code-side tech
names; 1511 XOR-0xAA name tables joined to bracelet inventory with
`wpn_gun` as generic item class and 64,846 excepted; 1512 47/51 reframed
as bracelet-instance properties with the reputation identification
withdrawn; 1513 property census over 26/227 blocks and two item types with
29 signed pairs; 1514 whole sdb layer decoded 45/45 with the offset
correction; UID-to-class table, exception, serializer VA and
keyed-record/port-save join open; zero product change; zero defects; four
ceiling starts unused; RE-C115 r1/G2/N3 content-layer consumption,
baseline/review 1514, interval 0/3, next 1515/by 1517). Preserve 1509–1514
canonical COMPLETED bodies, Iteration1411/history/136 lessons and all
accounting. C113 CLOSED PARTIAL finalr3 preserved; C112 CLOSED PARTIAL
finalr3; C111 PARTIAL finalr1; C110 PARTIAL finalr2; C109/C108/C107/C106/
C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL;
C100/C099/C098 COMPLETED; C097/C096 PARTIAL; C095/C094/C093 COMPLETED
unchanged. After verified transition activation, ONE verified existing
@task C114 reporter with fresh parent-clock UTC/unique complete
result/ack BEFORE 1515. Reviewer does not edit STATE/status/RESULTS_RU/
implementation/tests/evidence, dispatch, activate, stage or commit.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/pause/
mode/owner/input/intervention/protected roots. Only operator clears STOP;
C089 clearance is not perpetual.
