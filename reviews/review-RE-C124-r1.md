# RE-C124 r1 review — producer bound and joined for two NPCs; viewer consumer missing; extend

Decision: `extend_budget`; `cycle_id` `RE-C124`; `cycle_remains_open:true`;
`acceptance_met:false`; `cycle_closed:false`; `project_complete:false`. All THREE
canonical COMPLETED starts/reports 1551–1553 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1550, new review
baseline 1553, counted 3/10 (interval 3/3). Seven ceiling starts remain. Next
interval 0/2, next 1554, review by 1555 (then 5/10). Hard ceiling 10.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by reviewer.
REPORTS markers carry the three body_sha256/started_utc values consistent with
the assignment facts — no provenance variance to reconcile. `reporting:null`:
no pending reporting gate. Evidence files `evidence/product-iteration-1551.json`
through `evidence/product-iteration-1553.json` exist and agree with the REPORTS
bodies. Read-only spot-check confirms the shipped surface:
`replay/dialogue_entry.py` defines `native_reentry_state(page_keys,
selected_key)` with empty-page / non-reply / phrase-as-selection refusals;
`replay/input_play.py` calls the producer at the reply site;
`replay/cs_dialogue.py` guards both writes with `name not in WRITABLE_STATE
and name not in state`; `tests/test_dialogue_placement.py`
`test_a_second_npc_dialogue_re_enters` pins Alfey 13762/13763/13764 →
13765/close. Working-tree modifications outside this cycle preserved untouched
and unattributed.

## What the r1 interval actually did (versus the r1 plan)

1. 1551 SUPPORTED the native page-state binding with no product change. Dialog
   server global `[0x14088DE8]`; `D_Say` (0x1403FC10) → 0x14043D44 clears the
   reply buffer at `+0x1BC` then calls 0x14043CF8 with its own phrase key;
   `D_Answer` → the same 0x14043CF8 with the reply key; `D_CloseDialog`
   writes `[server+0x5528] = 1`; 0x14043CF8 allocates an 8-byte node
   `{0, key}` and appends it to the list at `+0x2C4`; 0x14043E8C counts it.
   Phrase plus answers are one list, phrase first; BT_VARS is read by
   predicates, never written by D_Say/D_Answer. The port result shape already
   matched, so no product change was warranted.
2. 1552 SUPPORTED the reply-write producer. Native `LastAnswer` (0x14043AA7)
   goes through the variable manager `[0x1407F9A0]` (vtable +0x1C, name +
   double) and clears the close flag; `LastPhrase` (0x14043220) follows. Each
   string has exactly one xref — those writers.
   `dialogue_entry.native_reentry_state(page_keys, selected_key)` returns
   `{LastPhrase: keys[0], LastAnswer: selected}`, refuses an empty page or a
   non-reply key, and cannot swap the pair by construction.
   `replay/input_play.py` now calls the producer at the reply site (cutover).
   Suite 725 → 726 OK.
3. 1553 SUPPORTED second-NPC re-entry and close. Re-entering Alfey raised
   `unsupported state write 'L23_alfey_povtor'` — the same defect shape as
   C119's read allowlist, since all ten save slots carry that variable and
   the native writer is name-agnostic. The write rule is now `in
   WRITABLE_STATE or carried by the state`, unknown names still fail closed,
   at both write guards. Observed: page 13762 (replies 13763/13764) → 13763
   gives page 13765 (replies 13766/13767) writing `L23_alfey_povtor = 3.0`;
   13764 gives a close request with no phrase. Corpus unchanged: 334 page /
   5 no-page / 19 unsupported graphs, 832 rows. Suite 726 → 727 OK.
4. Bounds kept: static reads plus in-tree product/tests only; no game launch,
   input, debugger, memory writes, authoritative/legacy writes, or unrelated
   process changes.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: page-state → reply producer → second-NPC write rule is
  one dependent chain on the same anchored producer across one interval.
- Control discipline held: the producer takes the page key list so the pair
  cannot be swapped; the widened write rule still fails closed on unknown
  names; the corpus census is re-pinned unchanged rather than widened
  silently. No fabricated pages.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY join
  through the existing evaluator; no native gameplay/input parity claimed.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.
- LOOP not stale. No user-only blocker, no new approval gate.

## Why extend rather than close or revise

The r1 acceptance asked for ONE anchored session-state producer joined
against the port evaluator state. That producer is now bound (reader/write
addresses, packaged Alfey anchor, evaluator join, observing regressions) and
the loop is proven for two NPCs — but the normal cycle shape (producers →
supported implementation → actual intended-consumer verification) is missing
its last step: the viewer still has no second-NPC surface. The pieces exist
and are already tested in isolation — `placed_person_entry`,
`placed_dialogue_page`, `native_reentry_state` — but no viewer consumes them.
Closing now would fragment that same loop across cycles; revising the method
is unwarranted (route not invalidated, no protected-file change, no repeated
equivalent failures with no in-plan alternative). A tight same-cycle
extension finishes the consumer verification within the normal 3–5 span
(3 spent + 2 = 5/10) and leaves the remaining hold-outs (random 8,
operand/tag-21 8, non-hero inventories 3, entity properties) out of scope as
distinct semantic outcomes.

## Next slice (RE-C124 r2)

RE-C124 r2/G2/N2, original baseline 1550, review baseline 1553, counted 3/10,
interval 0/2, next 1554, review by 1555 (then 5/10), hard ceiling 10. Join the
proven two-NPC re-entry loop to its intended viewer consumer: ONE visible
second-NPC (Alfey) page via `placed_person_entry` + `placed_dialogue_page` +
`native_reentry_state` with packaged text, reply, re-entry to the next page
or close, plus an observing regression that fails before and passes after —
or record the exact anchor-scoped reason the viewer cannot consume it.
Successor alternatives in order: entity-property reads behind branch
variables, non-hero item owners, node-tag switch via a small-tag dispatch
reaching a `D_Say` argument. Out of scope: random-range rows, operand/tag-21
semantics, C104–C123 recertification beyond reuse. No game launch, no input,
no debugger, no memory writes; no authoritative/legacy writes; run outputs
under `project_root/runs/`. Only operator clears STOP. The C104–C123 joins
are not recertified here.

## Handoff

Superseded r1 plan BEFORE this revision:
`reviews/archive/RE-C124/task-plan-r1.md`. Pre-revision reports BEFORE
metadata edit:
`reviews/archive/RE-C124/iteration-reports-before-r2.md`. Same-cycle
disposition (cycle_closed:false):
`reviews/archive/RE-C124/revision1-closure.json`. Recovery:
`reviews/transitions/RE-C124-r1-to-r2.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C124-r1-to-r2.json`. No reporter for
this in-cycle revision.
Default verifies authentic completed bridge/actual agent_id and
verify-revision; preserves 1551–1553 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting; aligns sole STATE/NEXT at
1553 (RE-C124 r2/G2/N2 at 3/10: 1551 page-state binding, 1552 reply producer
with input_play cutover, 1553 second-NPC re-entry with carried-write rule;
suite 727 OK; viewer consumer unverified, route intact; successor r2/G2/N2
viewer second-NPC join, review baseline 1553, interval 0/2, next 1554/by
1555); then revises to r2. No REPORTS reset, no cycle activation, no reporter.
Reviewer does not edit STATE/status/RESULTS_RU/product/evidence, dispatch,
activate, stage or commit.
