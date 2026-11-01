# RE-C115 r1 review — decoder is product code now; extend same cycle for the one consumer join

Decision: `extend_budget`; `cycle_id` stays `RE-C115`; `cycle_closed:false`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1515–1517 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1514, new review
baseline 1517, counted 3/10 (interval 3/3). Seven ceiling starts remain. No
close, no method change: the remaining work is the same content-anchored
outcome with one concrete consumer slice.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies, with a
spot-check of `replay/sdb_text.py`, `replay/inventory.py` and
`tests/test_sdb_content_layer.py` read-only greps (XOR_KEY, walk_sdb_auto,
technical_item_references — no re-analysis, no harness reruns). Committed
producer work is trusted per assignment. No product/game/debugger/research,
tests/builds/formatters, other agents or advisor sessions, staging or
commits by reviewer. REPORTS markers carry the three body_sha256/started_utc
values (1515 `07c658b4…`, 1516 `6e01e940…`, 1517 `b4cecee4…`) consistent with
the assignment facts — no provenance variance to reconcile. Unrelated
working-tree modifications are preserved untouched and unattributed to this
cycle. `reporting:null` confirms no pending reporting gate.

## Acceptance — decoder unified, corpora guarded, consumer still open

1. **SUPPORTED single decoder (1515/1517).** `replay/sdb_text.py` carries
   `XOR_KEY = 0xAA`, `walk_sdb(payload, xor_key=0)` (key transforms only the
   text bytes; exact-EOF contract kept) and `walk_sdb_auto` (both candidates
   must close; higher readability wins). Default `xor_key=0` leaves every
   existing caller byte-identical. 1517 moved
   `replay/inventory.py::technical_item_references` onto the shared decoder
   (duplicate-name ValueError and exact-EOF contract unchanged; still 1848
   names). `replay/item_catalog.py::resolve_item_inspection_detail` stays the
   one deliberate duplicate because it hashes XOR-encoded bytes against a
   pinned sha256 — rewriting it would churn a guarded pin, not behavior.
2. **SUPPORTED corpus guard (1516).** `tests/test_sdb_content_layer.py` (4
   checks, floor registered in `tests/run_all.py`) asserts the measured
   split: 27 magic-bearing plaintext, 18 magic-less = 16 XOR + 2 plaintext
   (`cities_tech.sdb`, `body_parts_tech.sdb`). Writing it falsified the 1515
   magic-decides-key claim; the comment now states the measured split. Suite
   **691 tests OK** (1515 also refreshed two pre-existing stale provenance
   pins in `kotar_reply_focus_preflight.py`, turning the suite green).
3. **SUPPORTED product census (1517).** Through the product decoder: 45
   tables, 21,518 records, 16 XOR + 29 plaintext. No re-derivation due.
4. **OPEN the intended consumer.** No display path uses the newly decodable
   tables beyond what already worked: no named dialogsphrases phrase set or
   user_interface label row is joined against a visible port surface with a
   stated contract. The r1 acceptance consumer items stay open.
5. **SUPPORTED bounds and pins.** Static reads only per assignment; no game
   launch, input, debugger or memory writes. No new observer framework.
   Optimization UNMEASURED.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim —
  including the 1516 falsification note and the 1517 deliberate-duplicate
  record.
- No fragmentation inside C115: one content layer, one shared decoder, one
  corpus test, one deduplication in the same outcome. First interval in
  several cycles with real product changes plus a test that caught a real
  claim error.
- Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.
  Optimization UNMEASURED. No user-only blocker or new approval gate.

## Why extend rather than revise or close

Why not close: the decoder is unified and test-guarded but unconsumed —
the named-phrase/UI-label join against a visible port surface is a stated
sub-step of this same content anchor, not a replaced outcome. Closing now
strands the newly decodable tables half-used after three real product
starts.

Why not `revise_approach`: the method is unchanged (static content-layer
work, no runtime, same anchor set: `sdb.pak` 45 members,
`[u32 uid][u32 len][len bytes]`, plaintext offset-4 vs XOR-0xAA offset-0,
`walk_sdb_auto` content decision). A narrower next slice under the same
method is an extension, not a method change.

## Same-cycle extension and handoff

Extend to **RE-C115 r2/G2/N3**, original baseline 1514, new review baseline
1517, counted 3/10, new interval 0/3, next 1518, review by 1520 (then 6/10),
hard ceiling 10. Same outcome — content-layer consumption
(dialogue/UI-anchored) — with one concrete next anchor: join ONE named
content row against the port (a named dialogsphrases phrase set or a named
user_interface label row, phrase key or label id, expected surface, exact
evidence, decode provenance stated) — or record the exact anchor-scoped
blocker. Only if that consumer needs it, re-attempt the registry-anchored
tail (UID-to-class table, 64,846 exception, serializer VA, keyed-record
join) as a bounded producer inside this outcome. Do not re-derive 1515/
1516/1517, re-scan writer/dispatcher/chain windows, or re-run body-wide/
header/count/array-family/UID-space/name-table/content-layer scans.
C114/C113/C112/C111/C110/C109/C108/C107/C104 joins stand as producers and
are not recertified. Milestone after either r2 outcome: content row joined
against the port, or honest PARTIAL close with the exact anchor-scoped
blocker and default selects the next G2 spine slice from STATE.

Superseded r1 plan BEFORE replacement:
`reviews/archive/RE-C115/task-plan-r1.md`. Pre-revision reports BEFORE
replacement: `reviews/archive/RE-C115/iteration-reports-before-r2.md`.
Same-cycle disposition (cycle_closed:false):
`reviews/archive/RE-C115/revision1-closure.json`. Recovery:
`reviews/transitions/RE-C115-r1-to-r2.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C115-r1-to-r2.json`. No reporter for
this in-cycle extension.

Default verifies authentic completed bridge/actual agent_id, runs
verify-revision, aligns sole STATE/NEXT at 1517 (RE-C115 r1 single decoder:
1515 XOR variant in product code with two stale pins refreshed and suite
green; 1516 4-check corpus test falsifying the magic-decides-key claim with
the measured 27/16/2 split and suite 691 OK; 1517 inventory on the shared
decoder with 45 tables/21,518 records census and one deliberate duplicate
recorded; consumer join open; r2/G2/N3 same outcome, review baseline 1517,
interval 0/3, next 1518/by 1520). Preserve 1515–1517 canonical COMPLETED
bodies, Iteration1411/history/lessons and all accounting. No REPORTS reset,
no cycle activation, no reporter. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/pause/
mode/owner/input/intervention/protected roots. Only operator clears STOP;
C089 clearance is not perpetual.
