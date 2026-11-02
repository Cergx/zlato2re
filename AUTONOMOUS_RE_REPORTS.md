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

<!-- re-start {"iteration": 1578, "iteration_id": "Iteration1578", "cycle_id": "RE-C131", "started_utc": "2026-11-02T22:22:00.624476+00:00"} -->

<!-- re-report {"iteration": 1578, "iteration_id": "Iteration1578", "cycle_id": "RE-C131", "outcome": "completed", "body_sha256": "7ed6f3c496dc25e37581ac0d2fb2f081fd646608a85672a8892d64b55954bc93"} -->
# Iteration1578 — RE-C131 r1 (Hero sheet as a person-parameter source)

Intended: give the `person parameter 'INTELLIGENCE'` refusal a real source.

Actual (static binding + product change + tests):
- the reader `0x140404F0` compares twelve names; INTELLIGENCE matches at
  `0x140405A3` (literal `0x14091824`) and its arm at `0x140405D1` jumps to
  `0x140408E5`, which calls the manager method `0x1400D4C0` with the person.
- `0x1400D4C0` reads `[person+0x60]` and combines it through `0x14007FB0` (id 10)
  and `0x1400619C` — a computed person statistic, not a raw member, so binding the
  formula statically is a separate task.
- the value itself is saved: `replay/hero_record.py` decodes the client's own
  sheet from the BT_HERO root record (seven attributes, intelligence index 4) and
  fails closed when it is missing or ambiguous. New
  `dialogue_entry.hero_parameters(world)` returns those seven attributes, and
  `placed_dialogue_page` / `open_placed_dialogue` accept
  `hero_sheet_parameters`, which merge under caller-supplied values.
- effect: `l1_3 (276,114)` `l1.p618_svet_1zav` now answers page **2061**
  (reply 2063); without the sheet it still refuses with the named message. Corpus
  342/842 -> **343/843**, failures 10 -> 9; items-only 338/838 -> 339/839.
- verification: one new placement test (sheet value, page, reply, refusal), the
  three corpus harnesses now supply the sheet, 26 placement tests OK, full suite
  **759 OK** (was 758), floor 25 -> 26.

Next (1579): the remaining 9 unsupported outcomes — three are random ranges with no
supplied seed (a caller contract, not a missing rule), four are the non-hero item
owners, one was this parameter, so the next slice should be chosen from what is
still undecided rather than from the count alone.
<!-- /re-report -->

<!-- re-start {"iteration": 1579, "iteration_id": "Iteration1579", "cycle_id": "RE-C131", "started_utc": "2026-11-02T22:38:13.680548+00:00"} -->

<!-- re-report {"iteration": 1579, "iteration_id": "Iteration1579", "cycle_id": "RE-C131", "outcome": "completed", "body_sha256": "a3c20b94621dfa34a6dec2219891fa7ca4e3955707c76a2aff038930f2f1b594"} -->
# Iteration1579 — RE-C131 r1 (day/night call-result target)

Intended: pick the statically decidable slice among the nine remaining refusals.

Actual (static binding + product change + tests):
- the last non-item, non-random refusal was `unsupported call result target
  'daytime'`, whose call is **`RS_GetDayOrNight` 0x06000000** (handler 0x14040D98).
  The handler's `push -1` gate passes for the packaged zero-argument calls, and its
  success path at `0x14040DAB` reads the clock object `[0x14088E14]` and calls its
  vtable slot **+0x0C** — the same session clock `RS_GetDaysFromBeginningI` reads at
  +0x18. The gate-failure constant `0x14091410` is 0.0 and is never reached by these
  calls.
- the arm now accepts the command as a call-result target and writes the
  caller-supplied value; a missing value raises
  `no clock source for the day/night flag` instead of guessing day or night.
- effect: `l14_2.p507_astrologist_leader` pages **8450** (8451, 8452, 8454) and
  `l9_3.p456_port_slut` pages **6017** (306, 1848, 308); `l9_3.p433_docks_ghost`
  still refuses elsewhere. Corpus 343/843 -> **344/844**, failures 9 -> 8.
- remaining 8: four non-hero item owners (script-transfer state) and four random
  ranges without a supplied seed (caller contract).
- verification: one synthetic test, three harnesses supply the flag, 70 targeted
  tests OK, full suite **760 OK** (was 759), floor 43 -> 44.

Interval 3/3: review due at this boundary.
<!-- /re-report -->
