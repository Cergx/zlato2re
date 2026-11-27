# RE-C363 r3 review — final bounded whole-function revision; cycle remains open

**Decision: `revise_approach` → RE-C363 r4/G3/N2.** Keep cycle `RE-C363`, baseline2262 and all three preserved partial/research-only starts/reports2263–2265 (cycle3/10). New review baseline2265, interval0/2, next2266, review by2267/before2268. No REPORTS reset, cycle closure, activation or reporter. `acceptance_met:false`; `project_complete:false`.

## Actual behavior and limits

The ordinary P55 route still reaches page11654/reply4293 and opens the person-bound 417-row `inv009_armor_trader` resource preview. It remains read-only: no merchant owner, generated stock, quote, funds test, debit, item transfer, stock refresh or native P55 Buy was observed. Iteration2265 added no product behavior, owner mutation, checkpoint change, graphical acceptance or native execution.

The Client→host→Server selector-0x0e transport is closed. Server subtype1 calls the two `0x14048518` passes and then `0x140484C8`; the latter uses mapped containers and key `0x140920A8 = MON_1_0_1`. R3 proves only that `0x1404CD28` rejects zero quantity, resolves a container through `0x14088DFC` and routes through `0x1404DBEC`. The retained `0x1404CAE8` listing stops at `0x1404CBBE`, before its mutation tail. Add/remove direction, source/target roles, item movement, funds preflight, partial-failure semantics and whether selector0x0e is purchase, sale or another transfer remain unbound. P55 mode1 merchant identity/item/quantity/price also remain open.

## Evidence assessment and correction

Explicitly read `AGENTS.md`, the cycle workflow, assignment, STATE through its sole NEXT, LOOP, GLOBAL/TASK/REPORTS/status, prior r1/r2 reviews and receipts, evidence2263–2265 and the retained r2/r3 source probes. `python tools/re_workflow.py status` returned `review_pending` with `reporting:null`. The r3 evidence records validator result0 failures across2593 files; no validator or product test was rerun by this review. The canonical stripped finish-body SHA is `509147c8a75cfa52dc2c47bbce209586409210343ef05fc146e8d00dc93ba5c1`, matching REPORTS; the retained file SHA is `f1494a99b9ba17cd474ba19daa80a4e50acf468ae6ca60455422d3729bfc9335`.

R3 did **not** decisively refute the purchase route: its own required Client quote/body and P55 identity joins were not completed, and both helper listings are incomplete windows. Equally, helper A's zero check is not a funds guard, and transport closure is not purchase proof. The next interval must classify the operation before implementing it.

## Final bounded route

1. **2266 — whole-function source gate, with immediate implementation only if complete.** Decode complete reached Server bodies `0x1404CD28`, `0x1404CAE8`, `0x1404DBEC`, `0x1404A04C`, `0x14048518`, `0x140484C8` and Client `0x1206DA08` plus both sides of `0x1206DBB0..0x1206DCD6`. Bind ABI/order, signed quantity, owners, key, guards, mutation order, partial failure and returns with known add/remove and wrong/missing/zero/negative/excess controls. Explicitly classify selector0x0e. Join exact P55 person/SEF identity to actor `+0xC/+0x10`, mode1 owner IDs, normal merchant side and one genuinely generated row/amount/price. If every named join closes and proves a purchase, implement the smallest ordinary buy in the same start; label any stronger port preflight/single commit as a port safety boundary. Otherwise retain the first missing edge, implement nothing and request early review.
2. **2267 — intended-consumer proof or focused repair only.** From ordinary P55, execute the proven buy and verify exact quote/debit/unit/stock refresh plus unchanged unrelated state. Reach an insufficient-funds refusal and identical same-receiver retry. Do not start this iteration if2266 stopped at the source gate. No direct-call or decoder-only acceptance.

C352 plus C363 now total six research-only starts without commerce. This is the final purchase interval, not another generic census or standalone callee probe. If2266 leaves a named gate open, the next review must close C363 honestly. PORT_ONLY one item/one proven buy direction only; no native/captured parity, sale/restock/general commerce, equipment, combat, other trader, save-schema expansion or whole-game claim. Optimization UNMEASURED. No user-only blocker; UA-C023-ATTACH remains optional/deferred and UA-OMO-VERSION fulfilled.

## Archives and default handoff

Archives: `reviews/archive/RE-C363/task-plan-r3.md`, `iteration-reports-r3.md`, `revision3-closure.json`. Recovery: `reviews/transitions/RE-C363-r3-to-r4.pre-revision.json`. Ready revision receipt, written last: `reviews/transitions/RE-C363-r3-to-r4.json`.

Default verifies the specialist bridge and binds its real run ID, runs `verify-revision`, aligns factual STATE/sole NEXT, then applies `revise`. Do not run closed-cycle `verify-transition`/`activate`, reset reports or dispatch a reporter. Keep Iteration2265, all history/lessons, mode/STOP/owner/roles and C362's acknowledged reporting state.

Recommended sole NEXT: **RE-C363 r4/G3/N2 — next2266, review by2267: classify selector-0x0e and close complete helper/quote/P55 mode1 owner/item/price semantics; implement in the same start only if every named join proves a purchase, then exercise one atomic ordinary P55 buy with exact owner/stock/funds refusal-retry (PORT_ONLY). Any remaining named source gap ends the purchase attempt at the next review.**
