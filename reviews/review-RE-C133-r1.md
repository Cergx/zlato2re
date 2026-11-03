# RE-C133 r1 review — arithmetic family bound, placed corpus refusal-free, viewer session wired; close COMPLETED

Decision: `close_completed`; `cycle_id` `RE-C133`; `cycle_closed:true`;
`acceptance_met:true`; `project_complete:false`. All three canonical
starts/reports 1583–1585 preserved verbatim (COMPLETED x3). No
failed/interrupted/research-only/unfinished IDs. Original baseline 1582,
final review baseline 1585, counted 3/10 (interval 3/3). Seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, GLOBAL,
USER_ACTIONS, active r1 plan/REPORTS/status, assignment and all three
canonical bodies. No harness reruns, no re-analysis, no product/game/
debugger/research, tests/builds/formatters, other agents or advisor
sessions, staging or commits by reviewer. REPORTS markers carry the three
body_sha256/started_utc values: 1583 `2a8ed812...` start
`2026-11-03T01:50:58.240855+00:00` COMPLETED; 1584 `6e0e8bcc...` start
`2026-11-03T03:56:44.975084+00:00` COMPLETED; 1585 `53bcbcf1...` start
`2026-11-03T04:24:15.837089+00:00` COMPLETED. `review` pending on this
cycle only, `reporting:null`; no other pending gates; `active_cycle`
RE-C133.
Evidence `evidence/product-iteration-1583/1584/1585.json` exist. Selectively
verified in code (read-only): `_arithmetic_value` plus the
`tag-50 (name, arithmetic)` store arm in `replay/cs_dialogue.py`
(`ARITHMETIC_TAGS=(14,15,16,17)`, `DIVISION_BY_ZERO=1e10`);
`configured_session_inputs` plus the TALK/reply forwarding and
`session_inputs` kwarg in `replay/dialogue_entry.py`/`replay/input_play.py`;
`TestArithmeticOperators`/`TestArithmeticCensus` in
`tests/test_cscript_dialogue_subset.py` and the pixel-path session test in
`tests/test_placed_dialogue.py`. Suite `763 -> 764 -> 765` and
floors are reported, not rerun here. Cycle file touches are port + tests +
evidence + REPORTS/STATE per REPORTS bodies; working-tree modifications
outside this cycle preserved untouched.

## What the r1 interval actually did (versus the r1 plan)

1. 1583 SUPPORTED more than the named store: the static case bodies decide
the whole family, so no runtime observation was needed. `FUN_1403A010`
switches on `[node+0x3C]` with `cmp eax, 0x32` through the absolute table
at `0x14090580`. Case targets: 0x0E `0x1403A33E` `faddp` (left + right);
**0x0F `0x1403A314` `fsubrp st(1)` (bytes `de e1`, left − right)**;
0x10 `0x1403A2EA` `fmulp` (left * right); 0x11 `0x1403A2A1` evaluates the
right child first, compares with 0.0 at `0x14090560`, returns `1e10` at
`0x14090550` on zero divisor, else `fdiv` (left / right). Tag 15 is
therefore arithmetic, not a comparison and not the second child. The older
second-child note came from a captured console log and is withdrawn; tags
6/8 are the comparisons (`fcompp`). The port now has `_arithmetic_value`
for tags 14..17 used by the operand path and by the new store arm.
Effect: tipograf leader `l1_2 (57,229)` answers page **5484** (5485, 5487)
once the day count is supplied, and with the session inputs the placed
corpus reaches **352 pages / 857 with zero refusals** (6 no-page). Without
a seed it stays 348 with the four `no random stream source` refusals. One
pinned expectation moved because the withdrawal was real:
`l14.p238_volxv` used a `0.0 − 11.0` node, so the predicate is
`-11 < slava` (14079 at or below −11, 14078 above); the test records the
withdrawal instead of silently re-pinning. The obsolete
`TestTag15StaysRefused` guard was deleted with its class; an over-broad
deletion also cut the `call_operand_graph` helper (three tests broke) and
was restored. Suite **763 OK**, floors 46/27.
2. 1584 SUPPORTED the plan's ordered alternative: the viewer session-input
gap. Both viewer entry points passed `person_parameters`, `item_counts`,
`level_persons`, `dialog_enabled` and optionally `random_seed` — but not
the Hero sheet, the item-move census, `day_night` or `days_from_beginning`.
The concrete symptom is `l1.p618_svet_1zav`, which needs
`RS_GetPersonParameterI('Hero','INTELLIGENCE')` and refused interactively
with `person parameter 'INTELLIGENCE' is not a finite number` after the
corpus solved it. Fix: `dialogue_entry.configured_session_inputs`
assembles everything one configured save can supply — the Hero sheet
(INTELLIGENCE 9.0 for slot1), the 232-pair item census, the level person
table, `dialog_enabled {2: 100.0}`, `day_night` and the caller's
`days_from_beginning`/`random_seed`. The TALK key handler passes it, the
reply handler passes it via `**session`, and
`placed_view_at_player_pixels` accepts `session_inputs` while keeping its
old defaults for callers that omit it. The same pixel path now yields page
**2061** (reply 2063) for that person with the session inputs and keeps the
named refusal without them. Consumer check: `python replay/input_play.py
--slice` still resolves the l93_4 guardian (page 10082, replies
[10086, 568]) and writes its placed frame, so the explicit-input consumers
are unaffected. Limit stated honestly: the Tk TALK key was not clicked;
the test drives the exact function that handler calls, and the CLI slice
consumer was run for real. 8 placed-dialogue tests OK, suite **764 OK**
(was 763), floor 7 -> 8.
3. 1585 SUPPORTED exact coverage for the new family with no product change:
over all packaged `.cs` members tag 14 has **157 nodes in 83 members**,
tag 15 has **344 in 118**, tags 16 and 17 have **one each**, and tags
**13 and 18 have no packaged node at all** — so the implemented family
covers every packaged operator and nothing is silently missing.
Reachability is a different fact and it is now recorded: the placed corpus
evaluates tag 15 **23 times**, tags 16 and 17 **once each**, and tag 14
**never**. The sum arm is packaged widely but has no placed page that
observes it, which is why it is covered by a synthetic test rather than by
a placed acceptance. Pinned in `TestArithmeticCensus` (node counts, member
counts, absence of 13/18) so a repack or member change becomes visible.
Census test OK, suite **765 OK** (was 764), floor 46 -> 47.
4. Acceptance check. Item 1 MET for the named class and its ordered
alternative: the tag-15 store pages through the existing evaluation path
with the arithmetic binding and exact packaged anchors (5484 pinned; the
withdrawn `l14.p238_volxv` boundary re-pinned at −11 with the withdrawal
recorded); the viewer forwards the full session to the same pixel path
(2061 pinned with the session, named refusal without); the family census
proves no packaged operator is left out (13/18 absence pinned); no
fabricated pages. Item 2 MET: only the bounded evaluator state moved with
its observing regressions; the C104–C132 joins are not recertified here.

## Corrections and operational assessment

- One real correction inside the cycle: 1583's second-child reading of case
0x0F is withdrawn on disassembly evidence (`fsubrp st(1)`, `de e1`), and
the one pin built on it now records the withdrawal (`-11 < slava`).
No silent re-pin.
- One harness regression caught and fixed on the way: the obsolete-guard
removal also cut `call_operand_graph` and broke three tests; restored
before close — control discipline working as designed.
- No fragmentation: static family → viewer forwarding → surface census is
one dependent chain on the same evaluator path; the Kotar route and the
transfer/seed/day/clock/sheet arms did not drift.
- Control discipline held: static + save/package reads, checkable packaged
anchors, bounded product files plus observing regressions; no game launch,
input, debugger, memory writes, authoritative/legacy writes.
- Captured/admitted/PORT_ONLY labels unchanged: calculated PORT_ONLY
joins; the operator census is packaged state and `run_grants`/sheet/seed/
day-count/day-night stay caller session inputs with fail-closed refusals —
no native session parity claimed.
- Honest residual: the sum arm's `faddp` path is bound from disassembly and
covered only synthetically (tag 14 evaluated 0 times from placed entries);
the Tk TALK key itself was not clicked (function-level proof plus a real
CLI slice run).
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
speculated.
- LOOP not stale. No user-only blocker, no new approval gate: the next
slice is a bounded Tk observation plus existing tests. Optional user
actions cannot block it.

## Why close completed rather than extend or revise

The planned target — the tag-15 store as the last evaluator refusal — is
not just met but superseded: the whole packaged arithmetic family is
bound, the placed corpus is refusal-free with session inputs, the viewer
forwards the same session to the same pixel path, and the surface census
proves nothing is silently missing. Extending spends ceiling starts
refining already-joined arms or recounting the corpus. Revising keeps the
same outcome while trading a distinct successor for rewording. Decision:
close COMPLETED at 3/10 with seven ceiling starts intentionally unused,
and reselect below.

## Next slice (RE-C134 r1)

RE-C134 r1/G6/N3, baseline 1585, review baseline 1585, interval 0/3,
next 1586, review by 1589 (then 3/10), hard ceiling 10. Close the 1584
stated consumer gap with ONE observed Tk TALK-key admission through the
just-landed wiring: the exact handler (`TALK` → `configured_session_inputs`
→ `placed_view_at_player_pixels`), the named row `l1.p618_svet_1zav`
(page 2061, reply 2063) with window capture/pixel proof and verified
cleanup, plus the `--slice` regression (l93_4 guardian 10082,
[10086, 568]) so explicit-input consumers stay unaffected — or the exact
anchor-scoped reason it stays function-level. Ordered alternative (not a
co-target): native save/world parity for ONE joined effect (tipograf
`item` arithmetic store or one povtor write) with its exact save anchor.
Out of scope: corpus recounts, all-Saves rescans, node-tag switch beyond
the join, operand/tag-21/6/8/id-0/party-name/parameter/clock semantics
beyond reuse, route-cause retries, panel position-mapping retries,
screen-join retries, save-menu hunt, keyboard delivery retries beyond the
single TALK key, whole VM, debugger re-arm/single-step implementation
beyond the single observation, live patching, native actor
activation/AI/follow/combat, live pose/proximity, native close/audio/
world parity beyond the recorded join, new slot/schema, trade/door/
equipment/travel, parked campaign or C100–C133 recertification beyond
reuse. Bounded Tk observation with verified cleanup only; no
authoritative/legacy writes; run outputs under `project_root/runs/`. Only
operator clears STOP. The C104–C133 joins are not recertified here.

## Handoff

Final r1 plan BEFORE this genuine-cycle close:
`reviews/archive/RE-C133/task-plan-r1.md`. ALL THREE reports BEFORE
reset: `reviews/archive/RE-C133/iteration-reports-before-close.md`.
Disposition (cycle_closed:true):
`reviews/archive/RE-C133/closure.json`. Reporter inputs:
`reviews/archive/RE-C133/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C133-r1-to-RE-C134.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C133-r1-to-RE-C134.json`. ONE verified existing
@task C133 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1586. No reporter for a superseded revision (none exists).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1583–1585 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1585, then activates successor RE-C134 r1/G6/N3. New review baseline
1585, interval 0/3, next 1586, review by 1589. C132 CLOSED COMPLETED
finalr1 preserved; C131 CLOSED PARTIAL finalr1 preserved; C130 CLOSED
COMPLETED finalr1 preserved; C129 CLOSED COMPLETED finalr1 preserved;
C128 CLOSED PARTIAL finalr1 preserved; C127 CLOSED PARTIAL finalr1
preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL
finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED
PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121
CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1
preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL
finalr2 preserved; C117 CLOSED PARTIAL finalr2 preserved; C116 CLOSED
COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114
CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL
finalr3; C111 CLOSED PARTIAL finalr1 preserved; C110 CLOSED PARTIAL
finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL;
C102 COMPLETED preserved. Reviewer does not edit STATE/status/RESULTS_RU/
product/evidence, dispatch, activate, stage or commit.

## Executable decision

```text
decision: close_completed
cycle_id: RE-C133
current_revision: 1
final_revision: 1
original_baseline: 1582
review_baseline: 1585
counted: 3/10
N: 3
interval: 3/3
next: 1586
review_by: 1589
hard_ceiling: 10
preserved_iterations: [1583, 1584, 1585]
acceptance_met: true
cycle_closed: true
cycle_remains_open: false
project_complete: false
review_path: reviews/review-RE-C133-r1.md
archives:
  - {kind: task_plan, path: reviews/archive/RE-C133/task-plan-r1.md}
  - {kind: reports, path: reviews/archive/RE-C133/iteration-reports-before-close.md}
  - {kind: closure, path: reviews/archive/RE-C133/closure.json, cycle_closed: true}
recovery: reviews/transitions/RE-C133-r1-to-RE-C134.pre-transition.json
receipt: reviews/transitions/RE-C133-r1-to-RE-C134.json
receipt_kind: genuine_cycle_close
closed_cycle: RE-C133
reporter: one_verified_existing_@task_C133_reporter_before_1586
next_cycle:
  cycle_id: RE-C134
  type: observed Tk TALK-key admission of the session-input join
  global_milestone: G6
  N: 3
  revision: 1
  baseline_iteration: 1585
  review_baseline: 1585
  latest_review: reviews/review-RE-C133-r1.md
state_next: RE-C134 r1/G6/N3 at 0/10, review baseline 1585, interval 0/3, next 1586/by 1589
unresolved_blocker: sum arm faddp bound from disassembly but synthetic-only (tag 14 never evaluated from placed entries); Tk TALK key not clicked (function-level proof plus real CLI slice run); native session/save/world parity stays open
user_only_blocker: null
```
