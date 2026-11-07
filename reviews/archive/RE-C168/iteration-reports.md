<!-- re-reports {"cycle_id":"RE-C168","revision":3,"review_baseline":1751,"N":3} -->

# Active autonomous RE iteration reports

RE-C168 r3/G3/N3; original baseline1744/review1751, cycle7/10 (research-only1745–1751), new interval0/3, next1752/review by1754 AFTER authentic strategist bridge and verify-revision/revise. SAME reversible earned-sword532 outcome and FOUR ORIGINAL acceptance groups. Correct scalar/evaluator argument0xa vs skill lookup0x15, actual fresh-owner vs saved-record provenance and incomplete reached-path coverage; join item-row loader/actual input producers/admission/direction/inverse before supported implementation/ordinary action. Final THREE starts;10/10 mandates honest closure/reselection. No equipment implemented, synthetic stats, second ledger, fixture-only acceptance, REPORTS reset or reporter. Binding corrections reviews/review-RE-C168-r2.md; all SEVEN starts/canonical bodies below preserved verbatim.

C167 CLOSED COMPLETED finalr2: all FOUR ORIGINAL explicit restart groups supported; COMPLETED1741–1744,4/10/final interval1/2,six unused ceiling starts. Final plan/full REPORTS archived byte-exact under reviews/archive/RE-C167/ BEFORE this reset; r1 revision archives remain unchanged.1744 closes consumed session.publish restoration gap in harness only before identical same-child retry.1741 permanent nonempty-residue-test overclaim remains corrected; ordinary writer supplies real override/reset proof. Canonical bodies preserved verbatim.

C157/C158/C162 CLOSED PARTIAL original missing acceptance unchanged; C166 CLOSED BLOCKED bounded-entry correction retained. Project incomplete; optimization UNMEASURED. BACKGROUND ONLY, desktop terminally paused; mode/STOP/owner/roles/standing authorization unchanged. r2 is superseded, not a closed cycle. No substantive start recorded by reviewer. STATE/status/RESULTS_RU/LOOP/implementation/tests/evidence untouched.

<!-- re-start {"iteration": 1745, "iteration_id": "Iteration1745", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:03:30.640132+00:00"} -->

<!-- re-report {"iteration": 1745, "iteration_id": "Iteration1745", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "ea6244415680f93dde5f16d789308b1b531975e55882981d6d5bedd8a72b16de"} -->
Iteration1745 (RE-C168 r1/G3/N4, first start) recovered a bounded equipment-action contract from static and retained evidence; no runtime, no product change.

**Candidate.** The ordinary commander reply `7629` grants `SWR_1_02_1` (reference `532`, kind 0, `raw_flags=132`, `stack_limit=1`). `build/native-stage/scripts/herowear.scr` classifies it in group `Sword_bulat` with wear mode `onehand_wpn`, so the item identity and weapon class are bound to packaged sources.

**Route.** Client queued UI event `0x49` → `FUN_120697ec` → request builder `FUN_120a38e8` (mode 8 when `handler+0x1d4` is zero, else 7) → 24-byte request record (item index, mode, `0`, supplied owner, a second field of unknown meaning, `0xffffffff`) → Server receiver `1402D7E8` after source/destination/current-owner admission → dispatcher `1404A04C` → mode 7/8 handler `14044F80` → shared `FUN_140455C0`. The handler's kind switch accepts kinds 0–7 among others and lets 18/25 fall through before `FUN_140455C0`, so the sword class passes the receiver shape (shape only, not eligibility).

**Owner containers.** `actor+0x0c` as equipment owner and `actor+0x10` as current owner remains a hypothesis; the live Hero observed in earlier cycles had an empty equipment owner and no equip action was ever performed, so the mode 7 vs 8 direction is still unbound.

**Required inputs still missing.** The eligibility predicate `FUN_1205e390` compares item requirement dwords against context-stat getter values whose producer is unknown; `FUN_12003600(this+8, owner)` and the Client service global `DAT_12110efc` are also unmodelled. The kind-switch acceptance is not an eligibility or success claim.

**No desktop dependency established.** All remaining unknowns are decodable offline from the retained Ghidra dumps (`runs/iteration938-*`, `runs/iteration1367-*`): the predicate's getters and the mode 7/8 container direction. Fabricating stats or resuming the desktop route remains forbidden.

**Artifacts.** `runs/iteration1745-c168-contract/contract.json`; `evidence/product-iteration-1745.json`.

**Limits.** Static/retained-evidence contract only; the sword is not equipped, nothing ran natively, and no product or test changed.
<!-- /re-report -->

<!-- re-start {"iteration": 1746, "iteration_id": "Iteration1746", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:07:12.348918+00:00"} -->

<!-- re-report {"iteration": 1746, "iteration_id": "Iteration1746", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "55c43a33b83a07e5240813b28e78cff22acfb4728ca3be778e1c998a90c5aa61"} -->
Iteration1746 (RE-C168 r1/G3/N4, second start) completed the equipment eligibility predicate decode offline; no runtime and no product change.

**Method.** `FUN_120b2fb8` (Client vtable `0x12131340` slot `+0x58`, slot word at `0x12131398`) had no defined function boundary in the retained project, so it was created in a disposable copy and its compiled body listed. `CreateAndDump`'s decompiler output was empty for this program, so the hand-checked instruction listing is the evidence; that limitation is recorded rather than guessed around.

**Predicate.** Fetch the Client table row by index (count `+0x18`, bitmap `+0x1c`, array `+0x14`); a null row returns 0. Then for seven (field, getter) pairs — `row+0x38` → `0x1201fb10`, `+0x3c` → `0x12020620`, `+0x40` → `0x120205b8`, `+0x44` → `0x12020380`, `+0x48` → `0x12020550`, `+0x4c` → `0x120204e8`, `+0x50` → `0x12020468` — any field above 1 requires the corresponding getter to return at least that value, otherwise the predicate returns 0. It returns 1 when all checks pass.

**Critical finding.** The seventh getter `0x12020468` is a derived numeric value, not a configured hero-sheet scalar: it converts `[this+0x60]` through `0x1201b034`/`0x1201b1c4`/`0x12004794`, adds `[this+0x17c]` when `[this+0xc]` is set, adds 2 when `0x1201fab4(this, arg, 0x15) >= 0xa`, and clamps to `[1, [[0x12106ac0]+0x8c]]`. So eligibility for any item whose `row+0x50` exceeds 1 needs that Client character-sheet derivation chain.

**Candidate mapping.** For the sword `532`, the `.itm` opaque tail base as the Client row base remains a hypothesis; it is supported by the known weight field (`tail+0x0c` = `weight_units` 20). Under it the seven requirement dwords are `1, 1, 1, 1, 0, 0, 8`, so only `row+0x50` would demand a derived value of at least 8. This is stated as a hypothesis, not a joined fact.

**Next.** Confirm the tail→row mapping for `532` and decode the four helper functions to size the derivation chain. If its input object is constructible only from unmodelled Client creation state, the honest outcome is a route-invalidation review, not fabricated stats. No desktop dependency has been established so far.
<!-- /re-report -->

<!-- re-start {"iteration": 1747, "iteration_id": "Iteration1747", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:13:03.063873+00:00"} -->

<!-- re-report {"iteration": 1747, "iteration_id": "Iteration1747", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "4bbafa946ff2e7fc7bf045a017b01435376a80e7d03a2a3a41d78744025e5752"} -->
Iteration1747 (RE-C168 r1/G3/N4, third start) decoded all four derivation helpers of the eligibility getter offline; no runtime, no product change.

**Helpers.** `0x12004794` is a pure float→int rounding helper (constant compare plus rounding bias, then `FISTP`). `0x1201fab4(spec)` reads a base value at `[sheet+spec*4+0x7c]`, adds modifiers at `[sheet+spec*4+0x198]` when `[sheet+0xc]` is set, refuses spec indices ≥ `0x1b`, and clamps to `[1, [[0x12106ac4]+0x8c]]`. `0x1201b1c4` evaluates one spec over the selected sheet record. `0x1201b034` selects a sheet record by id through vtable `+4`, stores the id at `[sheet+0x14]`, copies `0x47` dwords to `[sheet+0x50]`, then runs vtable `+0xc`/`+0x10` to rebuild the derived sheet.

**Getter.** `0x12020468` therefore evaluates spec `0xa`, rounds it, adds `[sheet+0x17c]` when `[sheet+0xc]` is set, adds 2 when spec `0x15` is at least `0xa`, and clamps to `[1, [[0x12106ac0]+0x8c]]`. So a requirement field above 1 needs the Client character-sheet spec evaluation — not a raw configured hero-sheet scalar.

**Consequence for the sword.** Under the still-unconfirmed `.itm` tail→row mapping, only `row+0x50` would carry a requirement (8), so eligibility would depend on that derived value. The chain is offline-recoverable, so no desktop dependency is established, but it needs three more facts: what configured hero data constructs the sheet object, the spec-index↔field mapping (the 78-name `IDSPEC_` table in `GoldenLand.exe` is the lead), and confirmation of the tail→row mapping for reference 532.

**Method.** Compiled-body listings from the retained disposable Client project; the `CreateAndDump` decompiler returned empty C for these functions, so instruction listings are the evidence and the limitation is recorded.

**Next.** Iteration1748 completes the interval and must then reach the mandatory review, which has to decide whether to invest in the spec chain or invalidate the route. No fabricated stats, no desktop attempt.
<!-- /re-report -->

<!-- re-start {"iteration": 1748, "iteration_id": "Iteration1748", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:20:15.609120+00:00"} -->

<!-- re-report {"iteration": 1748, "iteration_id": "Iteration1748", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "5cb824e0f2d4db91c6396f1d8d71484a30e2f5d9c0c637b17f596d13dd98e4b4"} -->
Iteration1748 (RE-C168 r1/G3/N4, fourth and final start of the interval) consolidated the equipment contract v1; no product change.

**New fact.** The Client item table `DAT_12110edc` and the eligibility service `DAT_12110efc` are both written by `FUN_120c92f8`, and `FUN_120c9554` zeroes the table. The reference list is capped at 256 entries, so no negative conclusion is drawn about other writers.

**Contract v1.** Candidate `SWR_1_02_1`/532 (kind 0, `Sword_bulat`/`onehand_wpn`); route Client event 0x49 → `FUN_120a38e8` (modes 7/8) → Server `1402D7E8` → `1404A04C` → `14044F80`/`FUN_140455C0`, with kind 0 passing the receiver switch; eligibility predicate `FUN_120b2fb8` with its seven (field, getter) pairs; derivation through `FUN_1201fab4`/`FUN_1201b1c4`/`FUN_1201b034`/`FUN_12004794` and the clamp globals.

**Open unknowns.** What configured hero data constructs the sheet base table; the 78-name `IDSPEC_` spec-index mapping; the `.itm` tail→row mapping for 532 (weight at `tail+0x0c` matches `weight_units`); mode 7/8 container direction; and the Client event producer, which is irrelevant to a port-driven action.

**Recommendation.** The remaining facts are offline-recoverable but form a multi-start chain. The review should first test whether `scripts/hero.scr` stats feed the sheet base table and whether spec `0xa`/`0x15` follow the IDSPEC order; if either fails, the honest outcome is route invalidation rather than fabricated eligibility.

**Limits.** Static and retained evidence only; no native execution, no runtime, no product change, no desktop attempt. `GlobalDataRefs` truncates at 256 references.

**Next.** The four-start interval is spent, so the mandatory interval review is requested now; no implementation or closure starts before the verified strategist decision.
<!-- /re-report -->

<!-- re-start {"iteration": 1749, "iteration_id": "Iteration1749", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:27:34.607664+00:00"} -->

<!-- re-report {"iteration": 1749, "iteration_id": "Iteration1749", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "32e9b2e081f0b59bd946d639fd5c80c08915cf6e52df9820fb80e550ce29d200"} -->
Iteration1749 (RE-C168 r2/G3/N3, first start of the extension) bound the Client sheet/service identity offline; no product change.

**Manager and selection.** `DAT_12110f28` is the Client party manager, whose vtable-initialized constructor is `FUN_120c92f8` (body `0x120c92f8..0x120c9552`, 603 bytes, one data entry reference at `0x12133384`). `FUN_120c54dc(manager)` resolves the selected character id: it checks `manager+0x434` against `-1` and the bitmap at `+0x3ec`/`+0x3f0`, otherwise returns `-1`. That id is the first argument the eligibility predicate receives.

**Sheet copy.** `FUN_1201b034(id)` selects the character record through vtable `+4`, stores the id at `+0x14`, copies `0x47` dwords to `+0x50`, then runs vtable `+0xc`/`+0x10` to recompute the derived fields. Because the base spec table sits at `+0x7c`, its entry 0 corresponds to record dword 11, so the 27-entry table maps onto record dwords 11..37.

**Existing repo knowledge.** `replay/hero_record.py` already documents the client's 71-dword Hero record order (`+0x04` strength, `+0x08` constitution, `+0x0c` dexterity, `+0x10` perception, `+0x14` intelligence, `+0x18` wisdom, `+0x1c` luck, `+0x20` reputation, `+0x24` experience, `+0x28` skill_points, `+0x2c` person_points) and states the configured save carries that record. `replay/hero_attributes.py` documents three of the seven predicate getters: `FUN_12020620` effective Strength (record `+0x04` through modifier type 6, bonus `+0x16C`, clamp `[1, DAT_12106AC0+0x8C]`), `FUN_120205B8` effective Constitution (record `+0x08`, modifier type 7, bonus `+0x170`), and `FUN_1201FB10` derived base from record `+0x70`.

**Next.** Read the configured RL_5 save's Hero record, extract dwords 11..37, and evaluate the sword requirement (`row+0x50 = 8` under the tail hypothesis) through the documented getter semantics. That is the cheapest discriminator for whether eligibility can come from a supported configured source. The `.itm` tail→row mapping and the spec-index↔IDSPEC mapping remain unconfirmed.

**Limits.** Static and retained evidence plus repo documents only; no runtime, no product change, no desktop attempt.
<!-- /re-report -->

<!-- re-start {"iteration": 1750, "iteration_id": "Iteration1750", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:30:06.205496+00:00"} -->

<!-- re-report {"iteration": 1750, "iteration_id": "Iteration1750", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "a03805374ec6041de0a6e6ca618fee35eece96ec245f4258dbc7f9df1b2fec73"} -->
Iteration1750 read the configured Hero's sheet from the save; no product change.

**Record.** The configured RL_5 `slot1.sav` BT_HERO root record (three candidates; root at body offset 12) decodes with the documented order: strength 8, constitution 11, dexterity 20, perception 13, intelligence 9, wisdom 7, luck 11, reputation 51, experience 19389, skill points 13, person points 91. Dwords 11..37 hold 27 small integers `[1,1,1,1,1,1,1,0,0,15,0,0,0,0,0,2,5,1,1,2,5,1,1,1,5,1,1]`, matching the 27 `nSKILL_*` names; dwords 47..59 hold the optional table `[44,-1x8,2,3,-1,-1]`.

**Eligibility impact.** Under the tail→row hypothesis the sword requirement is `row+0x50 = 8`, served by getter `0x12020468` (spec `0xa`, plus 2 when spec `0x15` ≥ `0xa`, clamped to at least 1). Whether 8 passes therefore depends on which skill slot spec `0xa` denotes. The skill block contains several values ≥5 (15, 5, 5, 5) and mostly 1s, so the answer may go either way; eligibility remains undetermined.

**Producer availability.** `scripts\hero.scr` carries per-preset `skills:` blocks with `SKILL_<NAME> <value>` tags (Fighter: ATHLETIC 2, WPN_SWORD 1, CRITICAL_HIT 2, TACTIC 2). The tag names are packaged; the engine maps them to record slots.

**Next.** Decode the server person-script skill-tag mapping — the same loader mechanism already proven for strength..reputation at `+0x0FF0..` — to recover the 27-slot enum order, then evaluate spec `0xa`/`0x15` against this record.

**Limits.** Read-only configured-save and static analysis; no runtime, no product change, no desktop attempt. Skill enum order and `.itm` tail→row mapping remain unconfirmed, so no eligibility claim is made.
<!-- /re-report -->

<!-- re-start {"iteration": 1751, "iteration_id": "Iteration1751", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:38:02.886207+00:00"} -->

<!-- re-report {"iteration": 1751, "iteration_id": "Iteration1751", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "fbb0c07ca82e8bd0f67d324b8ea5300a116be9208eb0add50067550015b4141b"} -->
Iteration1751 recovered the skill enum order from the image; no product change.

**Skill order.** `GoldenLand.exe` carries the only `SKILL_<NAME>` table in the game modules — a contiguous 27-entry NUL-terminated string table at file offset `0x52e6c..0x5300e`. Order: GODSMAG, ELEMMAG, LGHTMAG, DARKMAG, SHADMAG, NATRMAG, ATHLETIC, WPN_CRUSH, WPN_STAFF, WPN_DIST, WPN_SPEAR, WPN_THROW, WPN_SWORD, WPN_AXE, WPN_HAND, SCOUT, TRADE, MAGICUSE, STEAL, HACK, HEALING, TALKING, SMITH, IDENTIFY, CRITICAL_HIT, ALCHEMY, TACTIC.

**Cross-check.** Read in that order, the configured RL_5 Hero block is `[1,1,1,1,1,1,1,0,0,15,0,0,0,0,0,2,5,1,1,2,5,1,1,1,5,1,1]`: WPN_DIST 15 on a strength-8, dexterity-20 Hero (a plausible archer), WPN_SWORD 0, TRADE 5, HEALING 5, CRITICAL_HIT 5. The shape fits the character, but this is plausibility, not proof of the parser mapping.

**Eligibility split.** Under the straight-copy hypothesis, spec `0xa` = WPN_SPEAR (0) and spec `0x15` = TALKING (1); getter `0x12020468` then clamps to 1 and the sword requirement 8 fails, so item 532 would not be equippable by this Hero. Under a derived spec table or a different `.itm` tail base, the 8 may compare against another stat and pass. The two unbound links — the service `+0x7c` build path and the `.itm` tail→row base — now decide invest-vs-invalidate.

**Decision needed.** Either decode the packed `GoldenLand.exe` routines that build the service spec table and parse the `.itm` tail (bounded but expensive), or invalidate the equipment route for this Hero and keep the earned-sword fact only.

**Limits.** String-table order is strong evidence, not a decoded parser mapping. No runtime, no product change, no desktop attempt.
<!-- /re-report -->

<!-- re-start {"iteration": 1752, "iteration_id": "Iteration1752", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:45:51.717735+00:00"} -->

<!-- re-report {"iteration": 1752, "iteration_id": "Iteration1752", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "baef5dd3daabc2a9bdd70b6225def07e4fc0ca6f50dfc52f359fe4c7ed5f267c"} -->
Iteration1752 bound the object that owns the eligibility inputs; no product change.

**Proxy.** `DAT_12110efc` is a 0x28c-byte per-actor proxy created in `FUN_120c92f8`: operator new at `0x120c93e0`, constructor `FUN_120b3784` at `0x120c93c1`, stored at `0x120c93c9`. The constructor writes vtable `0x12131340` and sets id `+0x14 = -1`.

**Vtable.** `+0x04` `0x120b3990` fetches the character record by id; `+0x0c` `0x120b0278` and `+0x10` `0x120b0690` are the recomputes; `+0x14` `0x120b0fc4`, `+0x18` `0x120b1708`, `+0x1c` `0x120b1bf8`, `+0x20` `0x120b2080`, `+0x24` `0x120b2508`; `+0x58` `0x120b2fb8` is the requirement predicate.

**Selector.** `FUN_1201b034` (body `0x1201b034..0x1201b1c3`, 400 bytes) fetches by id, copies `0x47` dwords to `this+0x50`, then calls vtable `+0xc` and `+0x10`. Its null path zeroes `+0x14..+0xb0` and contains the only direct store to `+0x7c` (`0x1201b0d1`). A capstone scan of `.text` found 165 displacement-`0x7c` memory sites; no store into `+0x7c` appears in the recompute prologues' first 400 bytes, so the 27-entry table is at least initially the copied record dwords 11..37.

**Inputs are runtime state.** The recomputes read the party manager `DAT_12110f28` and iterate its `+0x6dc`/`+0x6e0` 12-byte records (flags byte `+0x8`, value `+0xc`). The predicate therefore consumes proxy fields refreshed from runtime-received character state, not packaged data.

**Consequence.** A calculated fresh-Hero port cannot produce these inputs from packaged sources alone without a new character-sheet producer. Two starts remain; the next one either completes the bounded decode of `0x120b0278`/`0x120b0690` or closes the cycle blocked with this invalidation evidence.

**Limits.** Static only; no runtime, no product change, no desktop attempt. The predicate's identity as the item-requirement check remains the earlier cycle's hypothesis, not a new fact.
<!-- /re-report -->

<!-- re-start {"iteration": 1753, "iteration_id": "Iteration1753", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:48:58.983950+00:00"} -->

<!-- re-report {"iteration": 1753, "iteration_id": "Iteration1753", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "fa7a0c3c1fc90c61ffc56bd1c25b17f0060010a7fbf3a698131ad125d6051abe"} -->
Iteration1753 settled the spec-table provenance; no product change.

**Recomputes do not touch the table.** A capstone store-displacement census of both recompute bodies — `FUN_120b0278` (`0x120b0278..0x120b068c`, 1045 bytes) and `FUN_120b0690` (`0x120b0690..0x120b07fb`, 364 bytes) — lists every store: no store lands in `0x7c..0xe8` on any register base. They write only stack locals, plus `FUN_120b0278` writing a 4-dword temporary at `[ebx+edi*4+4..0x10]` and one `[eax+0xfc]`.

**Consequence.** The 27-entry table at proxy `+0x7c` is not overwritten after the copy; it is the fetched character record's dwords 11..37 (or the null-clear on the failure path).

**Image is unpacked.** `GoldenLand.exe` has normal MSVC sections (`.text` 0x1000/0x40000, `.text1`, `.rdata`, `.data`, `.data1`, `.rsrc`, `.reloc`), image base `0x400000`, and an entry RVA `0x37b9e` with a standard CRT prologue — static decode is possible in principle.

**But the literal has no direct reference.** The `items\data\%i.itm` string at file offset `0x50820` (VA `0x450820`) has no absolute immediate, no absolute memory operand and no pointer slot anywhere in the image, so its loader must be anchored differently than the literal.

**Still open.** The `.itm` row layout the predicate compares (`row+0x38..+0x50`), the record source behind proxy vtable `+0x04` (`0x120b3990`), and the predicate's identity as the item-requirement check (earlier-cycle hypothesis). The last start is 1754, after which the mandatory 10/10 review decides the cycle outcome.

**Limits.** Static only; no runtime, no product change, no desktop attempt.
<!-- /re-report -->

<!-- re-start {"iteration": 1754, "iteration_id": "Iteration1754", "cycle_id": "RE-C168", "started_utc": "2026-11-07T04:52:00.021265+00:00"} -->

<!-- re-report {"iteration": 1754, "iteration_id": "Iteration1754", "cycle_id": "RE-C168", "outcome": "research-only", "body_sha256": "0202a5549c3bffa88db186cd9ddc7c109e9d598d30d430d3658fdfffde31360a"} -->
Iteration1754 traced the eligibility record to its source; no product change.

**Fetch.** Proxy vtable `+0x04` (`0x120b3990`) compares the requested id with `FUN_120c54dc(manager)` and returns `manager+0x5c0` only on equality; otherwise it returns NULL (`0x120b39ae XOR EAX,EAX; RET 4`). The proxy is only ever populated for the selected character.

**Setter.** `FUN_120b327c(this, buffer)` copies `0x47` dwords from the caller's buffer into `manager+0x5c0` (`0x120b328f ADD EDI,0x5c0; REP MOVSD 0x47`), calls `FUN_120c4dfc`, then `FUN_120c54dc` and `FUN_1201b034(proxy, selected id)` to refresh the proxy. Its only entry reference is the call at `0x120c5f53` inside `FUN_120c5e50` — manager vtable slot `+0x08`.

**Chain.** Item row → requirement predicate `0x120b2fb8` → proxy getters → proxy copy at `+0x50` and table at `+0x7c` → `FUN_1201b034` fetch → `manager+0x5c0` → `FUN_120b327c` ← received `0x47`-dword character record. The eligibility inputs are runtime-received character state, not packaged data, and a calculated fresh-Hero session has no such record.

**Recommendation.** Close the cycle honestly: the acceptance (a native-backed reversible equipment action for the earned sword 532) cannot be met without a new character-sheet producer or native recording. All four r3 starts and all ten cycle starts were research-only with no product change.

**Open.** The `.itm` row layout the predicate compares, the predicate's identity as the item-requirement check, mode 7/8 direction, the admission chain, and any supported character-record producer.

**Limits.** Static only; no runtime, no product change, no desktop attempt.
<!-- /re-report -->
