<!-- re-plan {"cycle_id":"RE-C440","revision":2,"status":"active","type":"Native-bound configured-save characteristic producer and conserved P382 to P618 weapon acquisition with real terminal owner/state consumer","global_milestone":"G3","baseline_iteration":2540,"review_baseline":2541,"N":3,"latest_review":"reviews/review-RE-C440-r1.md"} -->
# RE-C440 r2 — Configured-save P382 producer and conserved P618 weapon acquisition

## Outcome and accounting
RE-C440 r1 is REVIEWED PARTIAL at1/10 (PORT_ONLY), not closed. Its sole
start/report2541 remains `partial`; no failed, interrupted or unfinished ID
exists. R2 preserves the same cycle, original baseline2540 and all accounting.
Review baseline2541; **N3: starts2542–2544; review by2544**. Cycle1/10, hard
maximum10. No reporter or cycle rename.

The outcome remains one ordinary authored weapon-acquisition branch:
P382 equipment request -> exact `QST_1_0_1` handoff -> return to P618 ->
source-backed `BOW_1_01_1`713x1 and `ARW_1_0_2`919x50 once, with only
graph-proven GetWeapon/quest effects. R2 changes the method, not the target.

## Corrected route and first missing predicate
P382 is packaged only in `l1_3` at `(207,44)`, not the r1 plan's `l1_2`
`(208,49)`. The ordinary terminal admits page170/reply184 and then closes
without a page; it does not reach the equipment-request state. The fresh P382
evaluator refuses the script-local `intel` assignment because no current-person
parameter source supplies `INTELLIGENCE`. The P618 49/2068 diagnostic raises
`KeyError(0)`; it is not ordinary admission.

Evidence940 binds `0x05000001` as Hero -> `L1.P618_Svet_1Zav`,
`QST_1_0_1`971 amount1, with partial-exhaustion semantics and unclosed
provider+28/notification effects. No product state changed in2541.

C009/957, C012/960-961 and C013/962 already exhausted the static current-actor
producer route; C013 explicitly stopped that campaign. Evidence945/946 used
native slot0 and sampled values but did not bind the configured RL_5 save or
final calculated query. R2 therefore uses one materially different, bounded
native configured-save provenance acquisition, then immediate integration.

## 2542 — bind the exact configured-save query and transfer primitive
1. Resolve and hash the exact configured RL_5 save, load it only into the
   disposable runtime, and retain before/after save identity. Reuse the
   evidence945/946 P382 approach and initial-dialogue procedure; verify the
   loaded Hero and P382 actor names/keys before sampling.
2. At the real initial P382 page, capture one `RS_GetPersonParameterI(Hero,
   INTELLIGENCE)` execution: handler/helper entries, actor key, selected record
   pointer/selector, manager raw `+0x60`, required context/configuration inputs
   and final integer. Use reversible instrumentation with byte readback and
   verified cleanup. Captured values are evidence, never production seeds.
3. In the same bounded acquisition or retained native-byte fixture, close only
   the `0x05000001` provider+28 lookup, partial-exhaustion and notification/
   persistence effects required by the exact Hero->P618 QST971 amount1 call.
   If the configured save/actor/source cannot be bound, stop at that exact edge
   and request early review; do not resume getter/xref/static-selector walks.

## 2543 — integrate the minimum producer and conserved transfer
1. Reuse `replay/cs_dialogue.py`, `replay/dialogue_entry.py`,
   `replay/placed_session.py` `_owners_after_item_commands`,
   `apply_person_item_moves`, `hero_owner`, `script_owners`, `hero_record` and
   existing save readers. Add no second owner model, viewer or persistence schema.
2. Supply the current-Hero parameter calculation from the exact configured-save
   actor record and native-bound inputs. Permit the packaged local `intel`
   assignment only when that source is present, finite and identity-bound.
   Missing, wrong or ambiguous actor/source refuses before page publication.
3. Represent the exact transfer as one atomic candidate. Later
   `RS_TestPersonHasItem`/`RS_GetItemCountI` for P618 must consume the persisted
   non-Hero ledger. Validate source identity, packaged item, finite nonnegative
   amount and available source count with the measured partial semantics.
   Insufficient, unknown, ambiguous or wrong-context sources refuse with exact
   live owner/ledger/session/page/status/checkpoint preservation and same-control
   valid retry.

## 2544 — actual intended-consumer acceptance
Run one distinct OS child through the real ordinary terminal from the earned
L1_2 journey and exact configured source: P382 request/follow-up -> exact
transfer -> L1_3 return -> P618 offer/grant -> close/re-entry and continued
ordinary movement. Retain exact Hero and P618 owner rows, committed variables,
ordered requests, page/last_reply, walker and no-duplicate state; parent/child
PID, argv, return, raw stdout/stderr bytes and source/resource/checkpoint hashes.
Re-run only the directly affected producer, transfer, evaluator, owner-reader
and travel tests after the final edit.

## Observable acceptance
- Exact P382/P618 pages and replies execute through ordinary commands from a
  source-backed earned route, with no manual dialogue or item state.
- The configured-save current-Hero INTELLIGENCE value is calculated from bound
  production inputs; missing/wrong/ambiguous source refuses rather than using
  captured5, a template or a silent default.
- Native-bound transfer semantics conserve item identity/quantity across Hero
  and P618 with measured partial behavior; later recipient count queries see
  the persisted ledger.
- Bow713x1 and arrows919x50 appear once; GetWeapon/quest effects match only the
  exact authored graph. Wrong-choice, absent-item and repeat/re-entry controls
  preserve or change only source-predicted state.
- Refused producer/transfer/grant leaves the complete live
  owner/ledger/session/page/status/checkpoint unchanged; restoring the exact
  source and retrying the same control succeeds without duplication.
- One raw-byte process/source/resource artifact supports the actual terminal
  consumer. Claims remain PORT_ONLY; no native/captured/graphical parity.

## Necessary reuse and boundaries
Reuse `replay/placed_terminal.py` ordinary travel/go/open/choose/inspect/owners,
`replay/placed_checkpoint.py` earned L1_2 journey, `replay/dialogue_entry.py`
configured session inputs and Hero sheet, `replay/cs_dialogue.py`, existing
item-command/owner ledgers, evidence939/940/945/946 and the exact P382/P618
packaged members. Reuse current tests for dialogue placement, item moves,
non-Hero owners, L1_2 travel and the ordinary terminal. Retain C009/C012/C013
as negative provenance; do not rediscover their static edges.

No manual LastPhrase/LastAnswer, captured intelligence, synthetic checkpoint,
new owner model/viewer/save schema, generalized characteristic/quest VM,
equip/unequip, commerce, combat or measured optimization. Native work is limited
to `runtime/disposable/work` under existing foreground/idle/input/cleanup gates;
authoritative/legacy/base roots remain immutable. C439's graphical proof tail,
C426/P333, full P251 child55/Diary and native absent-root allocation stay parked.
No user action; optimization UNMEASURED. G3 remains PARTIAL and
`project_complete:false`.

## Review and default handoff
Review early only on achieved outcome, failure to bind the configured-save
actor/query source, material route invalidation, necessary protected-file change,
repeated equivalent failure without a useful in-plan alternative, or immediate
safety stop. N is a maximum, not a quota. If acceptance is incomplete at2544,
close honestly at the first missing predicate and select a different task; do
not rename this outcome for more budget.

Default independently verifies the specialist bridge receipt/result, records the
pending review, runs `verify-revision` on
`reviews/transitions/RE-C440-r1-to-r2.json`, aligns STATE/NEXT, then runs
`revise`. Do not run `verify-transition`/`activate`, reset REPORTS or dispatch a
reporter. Preserve start/report2541 and all immutable archives. Latest review:
`reviews/review-RE-C440-r1.md`.
