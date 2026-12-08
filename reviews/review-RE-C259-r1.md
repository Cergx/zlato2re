# RE-C259 r1 review — revise the SAME owned-item journey outcome

## Decision and accounting

**revise_approach; C259 remains OPEN, r1 -> r2/G3/N3.** Do not close,
activate a new cycle, reset REPORTS or dispatch a reporter. One COMPLETED start/
report2065 is preserved at1/10; late begin explicitly disclosed. Baseline2064
unchanged; new review_baseline2065, next2066, review by2068 before2069.
Nine ceiling starts remain; N is a maximum, not a quota. No failed/interrupted
start is present in this cycle's accounting. Early review was requested on
claimed achievement, but the concrete original-scope gaps below prevent closure.

## Independently inspected behavior and acceptance

Read AGENTS.md, the cycle workflow, LOOP, STATE header, active plans/reports/
status, evidence2065, commit7bcb168b7 and the changed source/test caller, current
_inventory_rows/print_item_detail, acquisition boundary and actual item PNG.
No game/debugger/research/test/build/agent launched; git inspection read-only.

- **1 PARTIAL, substantive detail supported.** The SAME captured session is
  used; ordinary farewell earns812/1000+1019/1 and the route subsequently reloads
  that earned guardian document. List items emits current rows. Key25:1019
  calls existing print_item_detail through StringIO; complete name, full Russian
  description and weight1 native unit/0.1kg with provenance are visibly readable
  in save-shots/09c-item-detail.png. No duplicate item resolver or parent owner.
  The successful detail has no before/after snapshot/photo/choice equality:
  test1132 compares only the FAILED call, then1136–1143 publishes successful
  output without an equal-state assertion. Source supports read-only intent;
  this is not demonstrated success-path preservation. Prefix-presence assertions
  also do not bind the exact name/description/weight, though retained pixels/body
  do contain the expected values.
- **2 PARTIAL, concrete empty-owner bug.** _inventory_rows returns None when
  hero_owner is absent (placed_terminal.py321–324). journey_list_items catches
  only that call, then enumerates rows OUTSIDE its try (input_play.py5374–5391).
  Fresh/Restart -> List items therefore reaches enumerate(None), an unhandled
  TypeError rather than the intended visible empty readout. This is a source-
  established defect, not a runtime rerun. The current test never clicks List
  items in either empty state. Key25:1019 stale detail after Restart DOES publish
  no-owner/unavailable and does not expose removed1019; Restart empty3354,643
  and fresh16546 are retained. The field itself remains populated; claim stale
  access refusal, not physical selection clearing. After inspection the route
  only reads Inventory/Journal then Restarts. Priest/travel/guardian interactions
  all occur BEFORE detail; continued carried-state interaction after detail is
  not exercised. This is a small missing joined consumer, not a new subsystem.
- **3 bounded source recovery supported; presentation limit retained.** The
  packaged_item_description wrapper restores the exact real callable BEFORE
  raising OSError; the reached button shows named refusal, snapshot/photo/
  choices compare equal, and the immediate identical button retry succeeds.
  Failure is pre-description-call injection, not corrupt-resource consumption.
  No explicit absence-of-partial-detail assertion or active-dialogue choice
  preservation observation: the item phase is page-free. Existing main-route
  action/Entry/capture gates cover these new interactions; background class
  remains opt-in/skip. No new blanket desktop-abstention claim.

The source-derived no-owner defect alone warrants revision. Do not infer a
successful detail mutation or broken continued dialogue from absent assertions.
Do not turn these finite original criteria into a declaration/pin/fault matrix.

## Exact correction and dependent outcome

1. Repair fresh/Restart List items through the existing no-owner semantics;
   _inventory_rows None is absence, not an iterable empty owner. Keep real
   resource exceptions named refusals and staged publication. Detail ordinal
   also currently reaches len(None), caught but misleading; apply one coherent
   no-owner contract to both selectors, not a second inventory model.
2. Exercise actual fresh/Restart List items and retained-key stale detail in the
   intended panel. Add observing regression only where not already covered.
3. Place emitted-row detail BEFORE an existing supported priest/travel/guardian
   continuation, or execute one supported interaction immediately afterwards.
   Compare relevant existing session snapshot, scene/Player/photo/choices around
   successful detail and the reached source refusal. Bind the exact supported
   amount/name/description/weight body from existing sources/fixtures; retain
   fitted pixels, then show continued dialogue/travel/Journal with carried state.
   Restart empty and fresh16546 remain the terminal check. No checkpoint work.

These are dependent completion of the original C259 acceptance1–3, not a new
outcome. Reuse current route/session, detail producer, packaged fixtures, readable
layout and gates. Concrete legacy leads remain read-only/non-native; no new
legacy search or native proof is needed just to fix the None caller mismatch.

## Limits, bottlenecks and factual corrections

Parent reports gated5/5 in54.523s; combined15 collected/4 UI skips/11 executed
OK in73.448s. Not rerun by reviewer. Full suite unrun; optimization UNMEASURED.
One bounded caller mismatch and misordered integration assertions, not evidence
for a new framework. Run only changed caller checks + intended panel after owner
edits; do not repeat the whole persistence proof chain as a new target.

PORT_ONLY text detail/calculated owner/widgets/callbacks, not physical input,
native inventory selection/grid/equipment/use/commerce/world-save parity. No
whole milestone/project completion. C258 stays CLOSED PARTIAL/frozen;
C255/C256/C257 COMPLETED and C254 PARTIAL unchanged. Optional UA-C023-ATTACH
remains deferred; no user-only prerequisite. LOOP/STOP/mode/owner/roles unchanged.

Evidence2065 recorded_utc is2026-11-17T01:20:00Z, later than the retained
acquisition boundary2026-11-16T14:12:10Z and durable begin14:15:48Z/commit.
Parent should append the timestamp inconsistency and late-start disclosure to
factual STATE; do not rewrite canonical evidence/report bytes or invent runtime
chronology. Keep full searchable STATE and lesson high-water, Iteration2065.

## Handoff

Verbatim r1 plan/reports/global/actions archived under reviews/archive/RE-C259;
revision1-closure.json is a superseded PLAN disposition, cycle_closed:false.
Ready receipt reviews/transitions/RE-C259-r1-to-r2.json is written last.
Parent verifies bridge identity/role/success/actual usage/nonempty result, then
verify-revision, aligns sole NEXT to C259 r2/G3/N3, and revise NOT activate.
Pending status remains parent-owned. No closed-cycle reporter input paths.
