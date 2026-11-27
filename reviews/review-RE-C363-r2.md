# RE-C363 r2 review — revise the same purchase outcome through a decisive helper/owner gate

**Decision: `revise_approach` → RE-C363 r3/G3/N3.** Keep cycle `RE-C363`, baseline2262 and both preserved partial research-only starts/reports2263–2264 (cycle2/10). New review baseline2264, interval0/3, next2265, review by2267/before2268. No REPORTS reset, cycle closure, activation or reporter. `acceptance_met:false`; `project_complete:false`.

## Actual behavior and limits

The ordinary P55 route still reaches page11654/reply4293 and opens the person-bound 417-row `inv009_armor_trader` resource preview. It remains read-only: no merchant owner, generated stock, quote, funds test, debit, item transfer, stock refresh or native P55 Buy was observed. Iteration2264 added no product behavior, owner mutation, checkpoint change, graphical acceptance or native execution. Evidence `product-iteration-2264.json` is authoritative; its recorded validator result is0 failures.

The Client→host→Server transport is now closed: Client pushes three words `(amount,0,1,0x0e)`; GoldenLand serializes them; Server `0x140294A0` dispatches `.data1` `0x1408F834` to `0x140299DA`, which calls `0x1402F0A8` with subtype1 and the third word. This does **not** establish that the first word is Hero balance, that selector0x0e is a purchase, or that actor fields `+0x4D4/+0x4E4/+0x4E8` are inventories.

## Decisive correction

The retained full Server disassembly narrows the missing contract without another generic census. Subtype1 calls `0x14048518` with `(+0x4E8,+0x4D4,0)` and `(+0x4D4,+0x4E4,0)`, then for a positive third word calls `0x140484C8(+0x4E4,+0x4D4,amount)`. `0x140484C8` resolves both arguments as mapped container IDs, invokes the already-bound add primitive `0x1404CD28` on the second and remove primitive `0x1404CAE8` on the first with constant key `0x140920A8`, and returns1 on the normal path. Existing evidence1138 establishes that removal is void, may drain available matches and ignore leftover demand; therefore this caller is not proven to preflight funds or commit atomically. `0x14048518` resolves two containers and iterates source slots into `0x1404A04C`; its exact owner/mutation semantics remain unbound.

The mode1 route is concrete but not joined: `FUN_14018990` passes actor `+0xC/+0x10` and the inventory name to `0x1404B1C0` at `0x14018D19`. Product800 is a mode0 restore control, not P55 stock proof. Exact P55 owner/container names, normal merchant versus decreased personal side, generated item/reference/quantity and price remain open.

## Bounded route

1. **2265 — close or decisively refute the source contract in one batch.** Reuse the retained full disassembly, product1138/883 add/remove contracts, C179/1832/1833 loader/ID maps, C352 Client maps, product800 mode0 and product941 transport. Resolve `0x140920A8`; decode complete `0x140484C8`/`0x14048518` bodies and `0x1404A04C`; bind argument order, container owners, item key, guards, partial-failure behavior and return semantics with known-positive add/remove and wrong/missing-container controls. Bind Client `0x1206DA08` and panel `+0x24C/+0x250/+0x254` to the selected item/reference, quote and transmitted amount. Join exact P55 person identity to actor `+0xC/+0x10`, the mode1 owner IDs and one genuinely generated merchant row/amount through the existing inventory RNG/fill and item catalog. If selector0x0e proves to be an unrelated transfer, or the owner/item/price/guard join remains open, stop before product code and review early; no blind native Buy hunt.
2. **2266 — implement only a proven purchase.** Add one bounded action to the existing ordinary `replay/placed_terminal.py` consumer. Prepare quote, Hero debit, one-unit item delta and merchant-stock delta before publication. If native helpers are non-atomic, the port must use an explicit preflight and single commit and label that as a port safety boundary, not native parity. Unknown item, absent/insufficient stock, insufficient funds, duplicate commit, malformed source or preparation failure preserves both owners, Hero money, unrelated rows/scalars/requests and the open offer; the identical valid retry commits once.
3. **2267 — intended-consumer proof or focused repair only.** From ordinary reachable P55, take11654→4293 and execute the source-backed buy. Verify exact quote, one-unit transfer, both live readouts and unchanged unrelated state; reach a consumer preflight insufficient-funds refusal and identical retry. Save refuses if no exact writer represents the new merchant mutation. Review early on achieved scope; do not manufacture a third start.

N3 is a maximum, not a quota. The named source gate in2265 is a hard stop: failure ends this purchase attempt at early review rather than funding another standalone callee/offset probe.

## Bottleneck, boundaries and handoff

C352's three research-only starts plus C363's two show fragmented producer↔commit acquisition. One final bounded interval is justified only because the exact helpers, their already-understood primitives and the mode1 caller are now identified. PORT_ONLY one P55 item/one buy direction only; no native/captured/admitted parity, generalized commerce, sale, restock, equipment, combat, other trader, save-schema expansion or whole-game claim. C352 stays CLOSED PARTIAL; C362 stays CLOSED PARTIAL with reporting acknowledged. Optimization UNMEASURED. No user-only blocker; UA-C023-ATTACH remains optional/deferred and UA-OMO-VERSION fulfilled.

Archives: `reviews/archive/RE-C363/task-plan-r2.md`, `iteration-reports-r2.md`, `revision2-closure.json`. Recovery: `reviews/transitions/RE-C363-r2-to-r3.pre-revision.json`. Ready revision receipt, written last: `reviews/transitions/RE-C363-r2-to-r3.json`.

Default verifies the specialist bridge and binds its real run ID, runs `verify-revision`, aligns factual STATE/sole NEXT, then applies `revise`. Do not run closed-cycle `verify-transition`/`activate`, reset reports or dispatch a reporter. Keep Iteration2264, all history/lessons, mode/STOP/owner/roles and C362's acknowledged reporting state.

Recommended sole NEXT: **RE-C363 r3/G3/N3 — next2265, review by2267: decisively bind or refute selector-0x0e helper/owner/item/price semantics and P55 mode1 merchant identity; only a proven purchase may proceed to one atomic ordinary P55 buy with exact owner/stock/funds refusal-retry behavior (PORT_ONLY).**
