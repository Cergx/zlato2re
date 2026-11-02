<!-- re-reports {"cycle_id":"RE-C131","revision":1,"review_baseline":1576,"N":3} -->

# Active autonomous RE iteration reports

C131 r1/G2/N3 (non-hero item-owner inventory source via save decode), baseline 1576, review baseline 1576; counted 0/10, interval 0/3, next 1577/review by 1580, hard 10. r1 inputs of C130 archived BEFORE the genuine-cycle close: final r1 plan `reviews/archive/RE-C130/task-plan-r1.md`, all three reports `reviews/archive/RE-C130/iteration-reports-before-close.md`, disposition `reviews/archive/RE-C130/closure.json` (cycle_closed:true). Review: `reviews/review-RE-C130-r1.md` (close_completed, cycle closed). No REPORTS reset by reviewer beyond this next-cycle header; 1574 COMPLETED, 1575 COMPLETED, 1576 COMPLETED preserved verbatim in the archives with their body_sha256/started_utc markers.
C130 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (1574 id-0 miss with guardian join, suite 756 OK; 1575 party-name gate with skotik join and corpus 342/842, suite 757 OK; 1576 non-hero owner reason recorded, suite 758 OK; seven ceiling starts unused).
Review: reviews/review-RE-C130-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C130/.
Recovery: `reviews/transitions/RE-C130-r1-to-RE-C131.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C130-r1-to-RE-C131.json`.
Default verifies authentic completed bridge/verify-transition, aligns sole STATE/NEXT at 1576 preserving 1574-1576/1411/history/lessons/all accounting, activates, then ONE verified existing @task C130 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1577. No reviewer activation/dispatch.
C129 CLOSED COMPLETED finalr1 at 3/10 preserved; C128 CLOSED PARTIAL finalr1 at 2/10 preserved; C127 CLOSED PARTIAL finalr1 preserved; C126 CLOSED PARTIAL finalr1 preserved; C125 CLOSED PARTIAL finalr2 preserved; C124 CLOSED PARTIAL finalr5 preserved; C123 CLOSED PARTIAL finalr1 preserved; C122 CLOSED PARTIAL finalr1 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2; C117 CLOSED PARTIAL finalr2; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL finalr2 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED preserved.

<!-- re-start {"iteration": 1577, "iteration_id": "Iteration1577", "cycle_id": "RE-C131", "started_utc": "2026-11-02T22:19:51.647689+00:00"} -->

<!-- re-report {"iteration": 1577, "iteration_id": "Iteration1577", "cycle_id": "RE-C131", "outcome": "completed", "body_sha256": "82cff178e9c159a97651f59aea1a59d11e6eddd015a8bec3cd373a9cc140cfec"} -->
# Iteration1577 — RE-C131 r1 (per-actor inventory source scoped)

Intended: bind the four non-hero item-owner rows through a save-derived
per-actor inventory source, or record the scoped reason.

Actual (research; the plan premise is falsified by measurement):
- the save does not carry actor inventories in a name-addressable way: none of
  the 114 per-level records of slot1 contains `P528` or `QST_1_0_44`, and only
  the hero record (`BT_HERO`) has a decoded wallet.
- the person records `scripts\persons\<name>.scr` have **no** inventory block;
  their measured keys are res_name, radius_see/hear, level, six stats,
  reputation, experience_value, reputation_delta, weapon, skills, magic, ai and
  sometimes trade_panel.
- ownership is established by the packaged item commands — `RS_PersonTransferItemI`
  0x05000001, `RS_PersonTransferAllItemsI` 0x05000003, `RS_PersonAddItem`
  0x05000004, `RS_PersonRemoveItem` 0x05000005 — with **796** calls naming **64**
  distinct owners (619 Hero; then Buyer_Of_Stolen 14, Kotar 10, Mine_Gmur1 10).
  That is script state, not save state.
- for the four rows, 17 transfer calls name an owner, all inside their own
  graphs. Every packaged transfer of `QST_1_0_44` is Hero -> Smith (three, in the
  smith graph) or Hustler -> Hero (one, guarded by the evaluated query), so no
  packaged path gives the item to the hustler.
- conclusion: the answer depends on cross-graph transfer order and on runtime
  trade, so the port keeps the named refusal; the 1576 four-row guard stands.
- no product change, suite unchanged at 758 OK.

Guidance for the review: either model packaged item transfers explicitly
(order-dependent state, a real design decision) or take a page-widening slice
that packaging or save data decides statically.
<!-- /re-report -->
