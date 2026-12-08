# RE-C444 r1 early review — revise to the bounded P251/P569 transfer route

**Decision: `revise_approach`; same open RE-C444 r2/G3/N3.**
`acceptance_met:false`, `gameplay_target_met:false`, `cycle_closed:false`,
`project_complete:false`. Baseline2552; r1 review baseline2552; final interval
2553,1/3; cycle1/10. Canonical start/report2553 remains `partial`; no failed,
interrupted or unfinished ID exists. R2 review baseline2553, next2554, review
by2556. Nine ceiling starts remain. No reporter, activation, REPORTS reset or
cycle rename.

## Actual behavior and limits

Iteration2553 added no product behavior. It retained the native
`0x05000001 RS_PersonTransferItemI` order `(source,destination,reference,amount)`,
handler`0x140401dc` and primitive`0x14048790`, and confirmed three production
defects by source inspection/control:

- `replay/cs_dialogue.py:624-645` reverses argument0/argument1 and writes the
  requested amount into the call result.
- The bare move arm at`replay/cs_dialogue.py:534-566` credits the destination
  without debiting the source.
- `replay/placed_session.py:494-515` looks for outgoing `source=="Hero"` in the
  script-owner ledger instead of the live Hero owner.

The P553 `QST_1_0_42` nodes151/219 have no placement in the six bounded levels
`l10_1/l10_2/l10_5/l11_1/l11_2/l1_3`. That is a bounded negative, not a
package-wide absence. No ordinary positive transfer, paper, P382 page274 pass,
P618 grant or equipment was obtained. All claims remain PORT_ONLY.

`runs/iteration940-command-contract/native-item-transfer.json` has
`cases_passed:0` and stops at provider vtable+28`0x1404A861`. Therefore positive
partial exhaustion, zero-source notification and allocation/persistence are not
runtime-proven by that fixture. R2 may implement only the retained static
command/order/result contract and must not claim full native transfer parity.

## Concrete supported alternative

The retained parse census identifies an exact transfer in the already-supported
ordinary P251 member `scripts\dialogs\scen1\l10_2_1.p251_king.d251.age.cs`:
nodes427/482 author`Hero -> L10_2_1.P251_King`, `QST_1_0_123`, amount1. C438
already retained the integrated ordinary route to packaged P251 placement
`l10_2_1 (139,114)`, including page13482→reply13497→9015→reply13499→close→
reopen13503. That accepted route did not execute this item branch.

The same census retains a bounded source-writer lead at
`scripts\dialogs\scen1\l14.p569_invisible_mage.d569.age.cs` node163:
`L14.P569_Invisible_Mage -> Hero`, `QST_1_0_123`, amount1. This is a two-member
lead, not proof of source acquisition, placement, guards or an ordinary path.
It is preferable to another P553 placement search because one endpoint is
already an integrated ordinary consumer.

## R2 executable interval — 2554–2556

1. **2554 — bind the exact P251/P569 route.** Reuse the retained census, C438's
   ordinary P251 route, the existing PAK resolver/parser and current evaluator.
   Revalidate both member hashes and node indices; retain command shape, ordered
   operands, enclosing displayed reply, predecessor guards, source/destination
   owner rows and the P569 source-acquisition path. Prove one ordinary displayed
   path that makes `QST_1_0_123` available to Hero and reaches one P251 transfer.
   If this bounded pair has no source-backed ordinary positive path, request
   early review; do not seed the item or broaden into a generic writer census.
2. **2555 — implement only the proven transfer contract.** Correct both evaluator
   arms and every directly affected caller/assertion. Represent source and
   destination explicitly; conserve both owners; stage Hero debit and script-
   owner credit privately; publish only after the complete command set accepts.
   Correct call-result mapping only to the retained proven1/0 behavior. Preserve
   owner metadata, checkpoint bytes, page, committed overrides, requests and
   session state on refusal. Provider allocation, notification/persistence and
   any unproven negative normalization remain named unsupported boundaries.
3. **2556 — ordinary intended-consumer acceptance.** Run one distinct OS child
   through the real ordinary terminal using only displayed choices from the
   proven source-backed context. Execute the exact transfer once, print source
   and destination owner rows plus call result, then close/reopen without
   duplication. Exercise wrong choice, absent source and repeat with complete
   pre/refusal/retry/post owner/ledger/request/session/page joins. Retain PID,
   argv, return code, raw stdout/stderr bytes and current source/resource hashes.
   Run only directly affected evaluator/owner/session/dialogue checks after the
   last edit, then the ordinary child once.

N is a maximum, not a quota. Review early on achieved acceptance, decisive
bounded absence, material route invalidation, necessary protected-file change,
repeated equivalent failure or immediate safety stop.

## Boundaries and operational assessment

No manual item seed, diagnostic dialogue state, synthetic checkpoint, native
parity, generic VM, second owner model, new save schema, Kotar paper grant,
P382 page274 bypass, P618 grant, bow/arrows, equip/unequip, commerce or combat.
C439 graphical proof, C426/P333, full P251 child55/Diary and native absent-root
allocation remain parked. G3 and `project_complete:false` remain PARTIAL.

The operational bottleneck is the missing source-backed ordinary transfer, not
budget or user assistance. R2 changes the consumer from unplaced P553 to the
already-integrated P251 route and uses the retained P569 writer as a bounded
source lead. Optimization is UNMEASURED; no user-only action is required.

## Archives and default handoff

Verbatim r1 plan and pre-revision reports are archived as
`reviews/archive/RE-C444/task-plan-r1.md` and
`reviews/archive/RE-C444/iteration-reports-r1.md`. The revision disposition is
`reviews/archive/RE-C444/revision-r1-to-r2.json` with `cycle_closed:false`.
Recovery preimage: `reviews/transitions/RE-C444-r1-to-r2.pre-revision.json`.
Ready revision receipt, written last:
`reviews/transitions/RE-C444-r1-to-r2.json`.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the completed RE-C444 r1 review/pending state, runs
`verify-revision`, aligns factual STATE/NEXT, then runs `revise`. Do not run
closed-cycle `verify-transition`/`activate`, reset REPORTS or dispatch a reporter.
Preserve start/report2553, its partial outcome, immutable finish body and all
archives. Latest review: `reviews/review-RE-C444-r1.md`.

Recommended sole Current NEXT: **RE-C444 r2/G3/N3 (baseline2552; review
baseline2553; cycle1/10; next2554; review by2556): bind one ordinary P569→Hero
`QST_1_0_123` source path to the exact P251 Hero→King transfer, repair the
existing evaluator/Hero/script-owner transaction, and verify one ordinary child
without seeded items. PORT_ONLY; RE-C444 remains open.**

Unresolved blocker: no user-only action. P569 source acquisition and the P251
enclosing reply/guards are technical dependencies; provider+28 and notification
effects remain unclosed and excluded from parity claims.
