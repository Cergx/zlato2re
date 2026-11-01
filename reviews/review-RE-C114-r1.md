# RE-C114 r1 review — registry mapped, UID space joined to bracelets; serializer open; extend same cycle

Decision: `extend_budget`; `cycle_id` stays `RE-C114`; `cycle_closed:false`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1509–1511 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1508, review
baseline 1508, counted 3/10 (interval 3/3). Seven ceiling starts remain. No
close, no method change: the remaining work is the same registry-anchored
outcome with a narrower next slice.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies. Committed
producer work is trusted per assignment: no harness reruns, no re-analysis,
no hash recompute. No product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by reviewer.
REPORTS markers carry the three body_sha256/started_utc values (1509
`e70b5b58…`, 1510 `a1d0bad9…`, 1511 `8c8e2e16…`) consistent with the
assignment facts — no provenance variance to reconcile. Zero product files
changed in all three starts per assignment. `reporting:null` confirms no
pending reporting gate.

## Acceptance — UID space joined, serializer and join open

1. **SUPPORTED initializer map (1509).** `0x1405CBF0` is an SEH-framed
   service initializer: arg 1 into file/stream service `0x140891BC`, then 14
   more globals from the init struct in `ecx`, including `0x14088DFC` — the
   object the `wpn_gun` destructor calls slot `+0x28` on to resolve a
   resource UID. Same service object feeds the save writer and the UID
   registry. No direct `call 0x1405CBF0` in the linear sweep — recorded
   unresolved, not assumed. Honest, no correction.
2. **SUPPORTED UID resource space (1510).** `Data/items.pak` holds 3,786
   members; 1,848 are `items\data\<uid>.itm` with UIDs 0..1847 dense, so
   instance `+0xa8` indexes a complete 0-based table. Sample UID 100 (152 B)
   is a resource definition with model/texture paths, not stats. All 1,848
   members searched for `wpn_gun`: 0 hits — tech names are code-side
   (descriptor string at `0x1409224C`).
3. **SUPPORTED name tables and bracelet join (1511).**
   `sdb\items\tech_names.sdb` (39,076 B) and `lit_names.sdb` (58,608 B)
   decode as `[u32 uid][u32 len][len bytes XOR 0xAA]`, 1,848 entries each,
   UIDs 0..1847 — exactly the resource space. Samples: 1 →
   `BRL_1_01_2` / «Простой каменный браслет», 50 → `BRL_1_08_2` /
   «Сложный платиновый браслет». Block header field two is an item UID:
   observed values 1/50/2/3/20/6/5/10/25 all resolve to bracelet entries.
   One header carries 64,846 — out of range, recorded as an exception. Hero
   body block array is a bracelet inventory; `wpn_gun` is the generic item
   class, not a weapon type.
4. **OPEN the serializer join.** Per-item property serializer VA unbound;
   keyed-record/port-save join open (stored base 51, per-item properties
   including the 47 item property, class-129 51-entry); exceptions 26760/
   29108 and the 64,846 header undispositioned.
5. **SUPPORTED no-product-change rule.** Zero product files changed in all
   three starts; static reads only. No bounded defect with a stated visible
   contract — no correction, none due.
6. **SUPPORTED bounds and pins.** Static only; no runtime. Standing 1454
   pins referenced, none recomputed — correct with zero product change. No
   new observer framework. Optimization UNMEASURED.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: one registry, one UID-space map, one bounded join in
  the same outcome. The C107–C114 sheet theme advances (runtime-computed →
  stored-47 → delegation → byte layout → single-class inventory →
  item-by-UID → named bracelet inventory).
- Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.
  Optimization UNMEASURED. No user-only blocker or new approval gate.

## Why extend rather than revise or close

Why not close: the UID space is mapped but unconsumed — the UID→class
code-side table (`g_pItemTechName` mapping UIDs to classes), the remaining
`sdb` tables under the same XOR scheme, the class-129 51-entry and the
64,846 exception are named sub-steps of this registry anchor, not a replaced
outcome. Closing now strands the mapped registry half-used.

Why not `revise_approach`: the method is unchanged (registry-anchored
static work, no runtime, same anchor set: `0x14088DFC`, `[ebx+0x28]`,
`push 0x104`, `0x14092260`, instance `+0xa8`). Revision is reserved for a
method change; a narrower next slice under the same method is an extension.

## Same-cycle extension and handoff

Extend to **RE-C114 r2/G2/N3**, original baseline 1508, new review baseline
1511, counted 3/10, new interval 0/3, next 1512, review by 1514 (then 6/10),
hard ceiling 10. Same outcome — registry-anchored UID-space and keyed-record
join — with one concrete next anchor: the code-side `g_pItemTechName` table
mapping UIDs to classes (UID behind the 47 item, UID behind the class-129
51-entry first), then the remaining `sdb` tables under the same XOR scheme as
a bounded producer, then the 64,846 exception disposition. Do not re-derive
1509/1510/1511, re-scan writer/dispatcher/chain windows, or re-run
body-wide/header/count/array-family scans. C113/C112/C111/C110/C109/C108/
C107/C104 joins stand as producers and are not recertified. Milestone after
either r2 outcome: UID→class table bound and keyed-record join recorded, or
honest PARTIAL close with the exact anchor-scoped blocker and default selects
the next G2 spine slice from STATE.

Superseded r1 plan BEFORE replacement:
`reviews/archive/RE-C114/task-plan-r1.md`. Pre-revision reports BEFORE
replacement: `reviews/archive/RE-C114/iteration-reports-before-r2.md`.
Same-cycle disposition (cycle_closed:false):
`reviews/archive/RE-C114/revision1-closure.json`. Recovery:
`reviews/transitions/RE-C114-r1-to-r2.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C114-r1-to-r2.json`. No reporter for
this in-cycle extension.

Default verifies authentic completed bridge/actual agent_id, runs
verify-revision, aligns sole STATE/NEXT at 1511 (RE-C114 r1 registry join:
1509 initializer mapping file service `0x140891BC` and registry object
`0x14088DFC`; 1510 dense UID space 0..1847 with code-side tech names; 1511
XOR-0xAA name tables joined to bracelet inventory with `wpn_gun` as generic
item class and 64,846 excepted; serializer VA, keyed-record join,
exceptions and class-129 51-entry open; zero product change; r2/G2/N3 same
outcome, review baseline 1511, interval 0/3, next 1512/by 1514). Preserve
1509–1511 canonical COMPLETED bodies, Iteration1411/history/lessons and all
accounting. No REPORTS reset, no cycle activation, no reporter. Reviewer
does not edit STATE/status/RESULTS_RU/product/evidence, dispatch, activate,
stage or commit.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/pause/
mode/owner/input/intervention/protected roots. Only operator clears STOP;
C089 clearance is not perpetual.
