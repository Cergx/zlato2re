# RE-C440 r2 early review — revise to a source-only calculated P382 route

**Decision: `revise_approach`; same open RE-C440 r3/G3/N3.**
`acceptance_met:false`, `gameplay_target_met:false`, `cycle_closed:false`,
`project_complete:false`. Baseline2540; r2 review baseline2541; final interval
2542,1/3; cycle2/10. R3 review baseline2542, next2543, review by2545. Preserve
both partial starts/reports2541–2542 and all eight remaining ceiling starts.
No reporter, activation, accounting reset or cycle rename.

## Actual behavior and corrected diagnosis

Configured RL_5 `slot1.sav` is resolved and hashed
`a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c`.
Iteration2542 observed no `GoldenLand.exe`; the selected safe-capture procedure
is attach-only, so it acquired no native query or transfer provenance. No
product behavior changed and no captured value was used as a seed.

R1/R2 conflated a diagnostic omission with the ordinary consumer. The direct
`evaluate_supported_dialogue` checks in `route-bind.json` passed no session
inputs, so their `no person parameter source for 'INTELLIGENCE'` result does
not prove that the ordinary terminal lacks that source. Production
`configured_source_snapshot` already reads `hero_sheet_parameters` from the
same save, and `PlacedSession._evaluate` forwards them. Existing placement
tests use that measured save field for P618.

The actual ordinary slot1 P382 result is page170/reply184 followed by
`closed_without_page`: a later-save farewell, not the initial equipment request.
Native evidence945/946 observed the initial request through the separate
slot0 route with `LastPhrase=0`, `LastAnswer=0` and
`L1_Svetlograd_n1_GetWeapon=0`. Loading slot1 therefore cannot produce the
fresh weapon branch merely by attaching a debugger. The first missing
predicate is a source-backed calculated fresh P382 dialogue context, not the
getter alone.

Evidence939 binds the exact packaged P382/P618 graphs and the conditional
`BOW_1_01_1`713x1 / `ARW_1_0_2`919x50 grant. Evidence940 binds
`0x05000001` as `(source,destination,item,amount)`, Hero -> P618
`QST_1_0_1`971 amount1, with positive partial-exhaustion semantics. The native
provider+28 allocation/notification internals remain open, but they are not a
prerequisite for modelling the observable authored transfer in the existing
PORT_ONLY owner ledger.

## R3 executable interval — 2543–2545

1. **2543 — source-backed fresh admission and conserved transfer.** Reuse
   `configured_source_snapshot`, `hero_sheet_parameters`, `cs_dialogue`,
   `dialogue_entry`, `PlacedSession._owners_after_item_commands`,
   `apply_person_item_moves`, `hero_owner`, `script_owners` and existing save
   readers. Add one tightly scoped calculated fresh P382 initial context from
   the packaged/native-bound initial values `LastPhrase=0`, `LastAnswer=0`,
   `L1_Svetlograd_n1_GetWeapon=0`; do not use diagnostic49/2068 state. Require
   the configured save's finite, identity-bound Hero sheet for `INTELLIGENCE`.
   Label this a calculated counterfactual dialogue context, not native
   fresh-save parity. Permit only the exact P382/P618 local result names and
   implement the exact positive `0x05000001` move as one atomic candidate:
   validate source, destination, packaged item and amount; debit the available
   Hero count and credit the persisted P618 ledger together. Missing, wrong,
   ambiguous or unsupported sources refuse before publication; no negative
   request or dynamic native allocation claim.
2. **2544 — actual ordinary consumer.** Run one distinct OS child through the
   real terminal from the calculated fresh P382 context at `l1_3 (207,44)`.
   Use only displayed choices through the equipment request/follow-up and
   exact transfer, close, select packaged P618 at `l1_3 (276,114)`, open, take
   the authored offer/grant, close/re-open and continue ordinary movement.
   Retain exact Hero and P618 owner rows, committed variables, ordered
   requests, page/last_reply, walker, PID/argv/return, raw stdout/stderr and
   source/resource/checkpoint hashes. Wrong-choice, absent-item and repeat
   controls must preserve or change only source-predicted state.
3. **2545 — final focused verification and reached repair only.** After the
   last edit run the directly affected evaluator, session, owner-ledger,
   dialogue-placement and travel tests, then the ordinary child acceptance
   once. Repair only a defect reached by that consumer; do not spend this
   interval on adjacent getters, provider internals or verifier polishing.

## Observable acceptance and boundaries

- The ordinary child executes the exact packaged P382 request/follow-up,
  Hero -> P618 `QST_1_0_1`971 amount1 transfer, P618 grant and continuation
  without manual LastPhrase/LastAnswer, captured5, a reward command or a
  synthetic checkpoint.
- The configured saved Hero sheet is an explicit calculated input; no claim
  equates it with a native fresh-Hero formula or native/captured parity.
- Source and destination counts conserve the exact item and quantity; later
  P618 count/presence reads consume the persisted non-Hero ledger. Bow713x1
  and arrows919x50 appear once, with only graph-proven GetWeapon/quest effects.
- Refused producer/transfer/grant preserves live owner, ledger, session, page,
  status and checkpoint bytes; restoring the exact source and retrying the
  same control succeeds without duplication.
- One raw-byte process/source/resource artifact supports the actual terminal
  consumer. Claims remain PORT_ONLY.

No GoldenLand/DXWnd launch, debugger, capture, manual dialogue state,
captured/template/default intelligence, new owner model/viewer/save schema,
equip/unequip, commerce, combat or measured optimization. Native provider+28,
native fresh-Hero parity, C439 graphical/focus/capture proof, C426/P333,
P251 child55/Diary and native absent-root allocation remain parked. G3 remains
PARTIAL and `project_complete:false`.

## Operational assessment and handoff

The attach-only limitation is method-specific, not a user-only prerequisite:
R3 deliberately removes native acquisition. C440 has two partial starts and
no product behavior; R3 must reach the real consumer, not another diagnostic
or evidence-only milestone. Optimization is UNMEASURED.

Verbatim r2 plan and pre-revision reports are archived as
`reviews/archive/RE-C440/task-plan-r2.md` and
`reviews/archive/RE-C440/iteration-reports-before-r3.md`; the revision
disposition is `reviews/archive/RE-C440/revision-r2-to-r3.json` with
`cycle_closed:false`. Recovery preimage:
`reviews/transitions/RE-C440-r2-to-r3.pre-revision.json`. Ready revision
receipt, written last: `reviews/transitions/RE-C440-r2-to-r3.json`.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the completed review/pending state, runs
`verify-revision`, aligns factual STATE/NEXT, then runs `revise`. Do **not** run
`verify-transition`/`activate`, reset REPORTS or dispatch a reporter.

Recommended sole Current NEXT: **RE-C440 r3/G3/N3 (baseline2540; review
baseline2542; cycle2/10; next2543; review by2545): source-backed calculated
fresh P382 context using the configured Hero sheet, exact conserved
Hero->P618 QST_1_0_1 transfer, then one ordinary P382->P618 bow/arrow consumer
with atomic refusal/retry. PORT_ONLY; C440 remains open.**

Unresolved blocker: no user-only action. Technical acceptance remains open;
no native provider/fresh-Hero parity is claimed.
