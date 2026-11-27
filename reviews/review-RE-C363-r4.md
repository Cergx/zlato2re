# RE-C363 r4 close review — purchase attempt ends; RE-C364 selected

**Decision: `close_partial` → RE-C364 r1/G3/N3.** Close `RE-C363` at final r4, baseline2262, starts/reports2263–2266 (4/10; final interval1/2). `acceptance_met:false`; `project_complete:false`. The r4 stop condition is met. No REPORTS reset, activation or reporter occurs until the archives and successor plan are verified.

## Actual behavior and correction

The ordinary P55 route still reaches page11654/reply4293 and opens the person-bound 417-row `inv009_armor_trader` resource preview. It remains read-only: no generated merchant quantity, source-backed price, funds refusal, debit, item transfer, stock refresh, native P55 Buy or graphical transaction acceptance was added.

C363 closed the Client→host→Server selector-0x0e transport and the `MON_1_0_1` key. The full `0x1404CAE8` body is retained. The final wording that add/remove direction is unbound is corrected by the existing corpus: product1138 proves `0x1404CAE8` subtracts/removes item quantity and deletes exhausted slots; product883 proves `0x1404CD28` adds/merges quantity; product786 supplies the trade-specific sibling callers. `0x140484C8` calls add on its second resolved container and remove on its first. The P55 source/target role names remain unbound.

More importantly, the reached selector-0x0e subtype1 path transfers **money only** through `0x140484C8`; it carries no item key, item count or item-container mutation. It is not sufficient evidence of a purchase commit. Product941's selector2 is an interaction transport control, not an item-transfer control. The item-side trade action remains a separate missing dependency. No purchase classification or purchase code is justified.

P55 person/SEF identity and `inv009_armor_trader` are already bound by product1821. Mode1 owner-pair semantics, one genuinely generated row/quantity, item valuation and the item-side action remain open. C352 and C363 total seven research-only starts without commerce. R4 repeated work already present in products1138/883/786 instead of first reconciling the corpus; another standalone helper/callee probe is not authorized.

## Evidence basis

Read `AGENTS.md`, the cycle workflow, assignment, STATE through its sole NEXT, LOOP, GLOBAL/TASK/REPORTS/status, the r3 review/receipt, evidence2263–2266 and the retained source probes. `python tools/re_workflow.py status` returned `review_pending` with `reporting:null`. Assignment reports validator0 failures across2594 files; this review did not rerun tests or validation. The canonical stripped report-body SHA is `2810b86af2702f4abcb69e905619284284c5a6df01238e8bbb58a3358827abce`, matching REPORTS. Evidence2266 file SHA is `25f39bc7db3eca6a62a538474234936d54fb97151a6474434fc41840bf8b4bc7`; finish-body file SHA is `72dac9d0e9f016bce97e563921775c201aa4ec6242b0f0cf6081343351eab905`.

## Successor — RE-C364 r1/G3/N3: one P55 merchant-stock producer

This is a distinct required-input producer, not a renamed purchase attempt and not purchase code.

1. **2267 — source gate.** Reuse products1138/883/786/800/921/1821/1826/2240/2241 and the C363 probes. Validate current authoritative bytes. Bind exact P55 actor `+0xC/+0x10` through creator `0x14018D19` and dual routine `0x1404B1C0` to the named trade-stock and personal containers. Recover the `.inv` row/loader mapping and select one actual `inv009_armor_trader` row with a source-supported positive, deterministic quantity under documented level/seed gates. Use the existing Hero money loader as positive control and missing/wrong/zero-quantity cases as contrasts. Join the selected container to Client panel `+0x190` and its row maps. Do not infer price from tuple ratios. If owner role or quantity remains open, stop without code and request early review.
2. **2268 — smallest producer and visible consumer.** Implement only that generated merchant record through existing `replay/inventory.py`, `item_catalog.py` and placed-preview paths. The ordinary P55 preview shows the exact generated item/reference/quantity with provenance; all other rows stay resource-only. No quote, Buy/Sell control, funds mutation, item transfer or synthetic quantities for unselected rows.
3. **2269 — intended-consumer proof or focused repair.** From ordinary reachable P55, verify page11654→4293 publishes the same generated record in the real terminal and existing graphical preview, then close/dismiss/reopen without duplication. Restart/load behavior must be deterministic or explicitly refused; a reached source/preparation refusal preserves owner/money/ledger/requests and the identical valid retry succeeds once. No detached direct-call or decoder-only acceptance.

Review baseline2266, next2267, review by2269/before2270. PORT_ONLY live-session stock only; no native/captured parity, generalized commerce, price, purchase/sale, item action, save-schema expansion or whole-game claim. Optimization UNMEASURED. No user-only blocker; UA-C023-ATTACH remains optional/deferred and UA-OMO-VERSION fulfilled.

## Archives and default handoff

Verbatim archives: `reviews/archive/RE-C363/task-plan-r4.md`, `reviews/archive/RE-C363/iteration-reports.md`; closure: `reviews/archive/RE-C363/closure.json`; reporter inputs: `reviews/archive/RE-C363/reporter-inputs.json`; recovery: `reviews/transitions/RE-C363-to-RE-C364.pre-transition.json`. Ready receipt, written last: `reviews/transitions/RE-C363-to-RE-C364.json`.

Default verifies the specialist bridge and binds its real run ID, runs `verify-transition`, aligns factual STATE/sole NEXT, then runs `activate`. Dispatch and verify one `re-results-reporter` for closed C363 and acknowledge it before begin2267. Keep Iteration2266, mode/STOP/owner/roles, all history/lessons and C362's acknowledged reporting state.

Recommended sole NEXT: **RE-C364 r1/G3/N3 — next2267 after verified C363 close/reporting: bind P55 mode1 stock/personal owner roles and one deterministic generated `inv009_armor_trader` row, then show that exact stock record through the ordinary terminal/graphical preview with no price or purchase behavior (PORT_ONLY). Any open owner/quantity source gate ends the interval without code.**
