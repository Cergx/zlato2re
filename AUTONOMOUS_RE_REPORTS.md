<!-- re-reports {"cycle_id":"RE-C179","revision":3,"review_baseline":1832,"N":3} -->

# Active autonomous RE iteration reports

RE-C179r3/G3/N3;baseline1825/review1832;cycle7/10,interval0/3,next1833/mandatory closure by1835. SAME source-supported P55/Межко purchase outcome and all four original acceptance groups. R2 exhausted N4; preserve research-only1826–1832/canonical starts/bodies verbatim. No report reset/cycle close/reporter; no buyable row/transaction; reported floor116. Final changed method: complete loader140489ec/resolver1404bc04 handle representation → actual person+0x10/manager14088df8 row/offer read → purchase caller/input producers/funds/admission/paired transfer, then implementation and ONE ordinary stdin child. Person vtable is not the loaded object's vtable; handle is not proven pointer; freed pointers are not established row arrays; absolute1408f534 avoids unresolved base/offset mismatch. Initialization is not current stock. Full source/caller acquisition grouped, no start-per-symbol/census/guessed values/fixture-only acceptance. Reachability conditional, exact inputs still missing; finite invalidation goes to early honest closure. All original atomicity/lifecycle/envelope requirements remain; no schema.

C178 genuinely CLOSED PARTIAL r3:research-only1823–1825/all3 starts archived VERBATIM under reviews/archive/RE-C178/;cycle3/10,final interval1/3,seven unused starts. Four reported relative decrement writers/P630 repeatability/P519 closing writes acquired;no distinguishing carried route,committed-reputation product or ordinary-consumer acceptance. Eight-hop graph/sampled ladders/source-adjacent constants do not prove global absence/exact executed thresholds. P404 placement l1_1 despite L1_2 namespace. Fresh configured slava remains candidate gap. No reputation hunt/substitute field or new sweep under C179.

Parent verifies authentic bridge/ready reviews/transitions/RE-C179-r2-to-r3.json,verify-revision,aligns factual STATE/NEXT and applies revise,NEVER activate. C178 reporting acknowledged; no new reporter. No RE while gates pending. Preserve all reports/lessons/deferred verdicts and append R2 claim qualifications without rewriting canonical evidence. BACKGROUND ONLY;desktop terminally paused;STOP/mode/pause/owner/roles/standing authorization unchanged;only operator clears STOP. No user-only blocker;project incomplete;optimization UNMEASURED.

<!-- re-start {"iteration": 1826, "iteration_id": "Iteration1826", "cycle_id": "RE-C179", "started_utc": "2026-11-07T21:45:04.844871+00:00"} -->

<!-- re-report {"iteration": 1826, "iteration_id": "Iteration1826", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "f5b50b5d286d5e8c8c0ec7a5bfeb4d238778e59948998fa5d5232a88a77455d0"} -->
Iteration 1826 was C179's required-input acquisition step: before any row becomes buyable, establish who populates merchant stock, what the `.inv` row fields actually are, and which purchase inputs remain unbound.

**No authored dialogue script populates the trade container.** Parsing every packaged `.cs` gives **37** members calling `RS_PassToTradePanel` (0x0700000D) and **zero** calling `RS_PersonAddItemToTrade` (0x05000006) or `RS_PersonRemoveItemToTrade` (0x05000007). The exact C177-bound person, `l2_1.p55_korchma_trader1.d55.age.cs`, has 121 nodes and carries only the panel request. So stock cannot come from dialogue-scripted additions; the panel must read the person's own SEF inventory resource. That is consistent with C177's chain and confirms the resource is the stock *source*, without yet binding how the panel reads it, what makes a row available, or how quantity and price derive.

**The row shape is now precise, and it corrected my own sampling.** `inv009_armor_trader.inv` holds **417** rows of `{'id': ..., 'nums': [five numbers]}` with **403 distinct technical item ids** (`HLM_1_01_1`, `MON_1_0_1` fifteen times for money, and so on) and **31 distinct numeric tuples**. A six-row print had shown only money rows and briefly suggested every row was `MON_1_0_1`; the full count disproves that, and the correction is recorded rather than quietly dropped.

**A price-shaped relation exists but is not a price.** The last pair is consistently a multiple of the preceding value — 2× (500→1000, 625→1250, 985→1970, 1545→3090), 3× (1→3) and 6× (1→6) — while the first three numbers also vary (1/10/100, 3/13/100, 6/16/100, 9/19/100). That is an observation about packaged data, not a finite price derivation.

**Existing native leads, cited not reproduced.** Prior evidence records `RS_PersonAddItemToTrade` → `0x140412A4` mutating a trade-container item's `+0x18` dword between 0, 1 and 2, which is the runtime state machine a purchase would use. It has not been bound to the panel's stock and price reads here.

**Still not acquired:** the receiver's behaviour beyond opening the panel, the row-to-offer projection and availability rule, quantity semantics, the finite price derivation and its inputs, the Hero funds test, and the transfer/debit order with its failure behaviour. Those are indispensable, so nothing was implemented and no row was made buyable; the floor stays 116.

Recorded honestly as research-only with no native parity claim. The bounded result is that C179's outcome is not yet reachable and that the next step must bind the panel's read of the SEF inventory resource and the price derivation from source, not from the numeric-ratio observation.
<!-- /re-report -->

<!-- re-start {"iteration": 1827, "iteration_id": "Iteration1827", "cycle_id": "RE-C179", "started_utc": "2026-11-07T21:47:30.937365+00:00"} -->

<!-- re-report {"iteration": 1827, "iteration_id": "Iteration1827", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "e550ce581cb48957b668e38065fe619a5f8506a48ec1233e81e025eadf20d3ac"} -->
Iteration 1827 bound the native trade-panel receiver statically, through the existing analysed Ghidra project rather than a fresh analysis pass.

**The receiver is an activation path, not a stock or pricing path.** `FUN_14041558` is 70 bytes at `[[14041558, 1404159d]]` and does three things: it guards on `FUN_14038c6c(-1)`; it calls `FUN_14028404(DAT_14088dc4, *(int *)(DAT_14088de8 + 0x2d4), *(uint *)(DAT_14088de8 + 0x2d8))`; and it sets `*(undefined4 *)(DAT_14088de8 + 0x5528) = 1`. It reads no inventory, no quantity and no price.

**Its helper resolves ids through bitmap-validated maps.** `FUN_14028404(this, param_1, param_2)` walks the object list at `this+0x1cf4` (count `+0x1cfc`, validity bitmap `+0x1cf8`), selects the object whose first dword equals `param_1` — a lookup **by id** — writes state 3 and `param_2` into slots `[300..303]` when empty, and separately bounds `param_2` against `this+0x256c` while testing the bitmap at `**(this+0x2564+0x4)`-style indexing to pick an entry by index. It activates and annotates an object; it does not project a merchant inventory.

**A prior mental model was wrong and is corrected.** `evidence/product-iteration-786.json` describes the add callback as looking up a "mapped item container" and passing `DAT_14089748`/`DAT_14089750`. The measured store forms are indexed: `MOV dword ptr [EDX + EBP*0x2 + 0x14089740], EAX`, `FIST dword ptr [EBP + EDX*0x2 + 0x14089740]`, `MOV dword ptr [ESI*0x8 + 0x14089740], EDX`. Those globals are **script-variable arrays indexed by id**, not one container object. The receiver result stands, but the earlier phrasing would have sent the next step into the wrong structure.

**Consequence for C179.** The Server-side receiver cannot supply stock projection, availability, quantity, price derivation, the funds test or the debit order. That chain must be bound elsewhere — most plausibly the client-side trade window or a dedicated inventory-resource loader — before any row becomes buyable. This is a route hypothesis, stated as such, not a measurement.

Nothing was implemented; the floor stays 116. Limits: static decompilation only, with Ghidra's known overlapping-global alias caveat, so offsets are reported as decompiled rather than re-derived from the byte stream, and no native parity is claimed.
<!-- /re-report -->

<!-- re-start {"iteration": 1828, "iteration_id": "Iteration1828", "cycle_id": "RE-C179", "started_utc": "2026-11-07T21:49:43.577040+00:00"} -->

<!-- re-report {"iteration": 1828, "iteration_id": "Iteration1828", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "51eff1549c53e712f5cd2969f4f0570e6ac52afc4fe2169b6903dceaaed64c0c"} -->
Iteration 1828 narrowed where a purchase price could come from and found the row consumer still unbound.

**The item file does not carry the tuple.** Resolving `HLM_1_01_1` through `sdb\items\tech_names.sdb` (39076 bytes, 1848 records, XOR-0xAA) gives reference **249**, and `items\data\249.itm` is 173 bytes with header words `(4, 249, 11, 132, 1, 26)`. Scanning every 32-bit word for the values the inventory row actually holds — 500, 1000, 625, 1250, 785 — finds **none** of them; the same holds for ref 812 (money, 118 bytes) and ref 248. So the `.inv` row tuple is **row-local** and is not projected from item data.

**A correction to my own tooling note.** `inventory.technical_item_references(payload)` raised `truncated header at 0 of 2` on that payload because it calls `sdb_text.walk_sdb(payload, XOR_KEY)` directly, while `walk_sdb_auto` walks the same bytes cleanly under key 170. The product helper is correct when handed the decoded table; my ad-hoc call was not. Recorded rather than glossed over.

**The load site is construction, not consumption.** `0x14023718` resolves to `FUN_140233d4` — `void __thiscall (this, param_1, param_2)` — which sets `*(this+4) = param_2`, clamps the object's string to `0x103` and copies it into `this+0x48`, copies `0x42` dwords alongside, and takes two integers from `FUN_1400129c(param_1, 0xffffffff)`. That captures a name and two integers; it does not read a row's four-to-six integers.

**This confirms a recorded open hop rather than inventing a result.** The 2026-10-04 audit already stated "item-row num semantics (price vs level-gate) need the row consumer — one hop open". It is still open: the consumer must be reached from the loader's handle path, not from this constructor.

Consequence: on this route the only remaining price carrier is the `.inv` row itself, and its semantics cannot be asserted before that consumer is bound. Nothing was implemented and no row was made buyable; the floor stays 116. Limits: the `.itm` scan tests for the specific values present in `inv009_armor_trader` and so does not prove no item file anywhere has a price field; the `(4, ref, N)` reading is an observation over three payloads, not a schema; static decompilation only, no native parity.
<!-- /re-report -->

<!-- re-start {"iteration": 1829, "iteration_id": "Iteration1829", "cycle_id": "RE-C179", "started_utc": "2026-11-07T21:57:29.490952+00:00"} -->

<!-- re-report {"iteration": 1829, "iteration_id": "Iteration1829", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "91c01b1ae1455f599ffccf1ab55e0a3a5fdc90d11082bf605f66972ed9c7b3f5"} -->
Iteration 1829 followed the loader-handle route r2 named and found that direct xref chasing ends at the constructor, which redirects the method rather than the goal.

**The inventory constructor has no direct caller.** `FUN_140233d4` has exactly **one** reference and it is a **DATA** reference from `0x1408f534` — a table slot, with no instruction at the source and no containing function. So it is a **vtable slot implementation**, and every invocation is an indirect dispatch. A caller walk cannot progress from here.

**The slot itself has zero attributed readers.** `GlobalDataRefs.java 0x1408f534` returns reference count **0**, so Ghidra does not attribute the dispatch. Per the project's own method note this is a missing attribution, not proof of unreachability — the same caution that says `CALLERS: (none)` is not disproof.

**What this rules out and what it requires.** It rules out continuing to chase call sites from `FUN_140233d4`, and it rules out treating `0x140233d4` as a called helper in a straight-line load chain. It requires identifying the vtable base and the class it implements, resolving the slot index of `0x1408f534`, and finding the invoker by slot or mask analysis — the repository already carries `VtableSlotDump.java` and `MaskSlotCallers.java` for exactly this — before the row parser and the offer/price reader can be reached through the virtual method.

The route is therefore redirected, not exhausted. Availability, quantity, price inputs, the Hero funds test and the paired debit remain unbound; nothing was implemented and the floor stays 116.

Limits: static queries only, no runtime tracing; a zero reference count reflects Ghidra attribution on a stripped binary rather than a proof of unreachability; no native parity or price semantics claimed.
<!-- /re-report -->

<!-- re-start {"iteration": 1830, "iteration_id": "Iteration1830", "cycle_id": "RE-C179", "started_utc": "2026-11-07T22:22:50.021649+00:00"} -->

<!-- re-report {"iteration": 1830, "iteration_id": "Iteration1830", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "01a0bef7e8ad12541623fc1c8f2be39b9b8c114f580e7380912333ff619f9df3"} -->
Iteration 1830 resolved the vtable and the class behind the loader-handle route, so the missing edge is now a named set of methods rather than a search direction.

**The vtable.** `0x1408f530` is the table base in `.data1` at file offset `0x83534`, and it holds eleven entries: `0x1402335c`, **`0x140233d4`** at **slot 1**, `0x14019784`, `0x1401977c`, `0x1402382c`, `0x14023e44`, `0x14023aa0`, then `0x1401977c` three more times, and `0x14023f94`. The table is bounded on both sides by non-pointer data — before it sits an MSVC exception-scope table (address/count pairs `0x140754cd/0`, `0x140754a0/1`, `0x140754af/2`) preceded by the exception signature `0x19930520`, and after it the bytes are ASCII. `0x1401977c` is a shared default occupying four slots.

**Two install sites only.** `FUN_14023e74` at `14023e7e` (`MOV [EBX],0x1408f530`) is the constructor; `FUN_14023ee0` at `14023f29` (`MOV [ECX],0x1408f530`) is the destructor, which also frees four pointer members at `0x158..0x164` and calls `FUN_1405cb6c`.

**The object is the inventory container, and its fields now have a producer.** The constructor calls `FUN_1405cb04`, installs the vtable, then zeroes members at `0x158..0x164` (four pointers), `0x168/0x16c/0x174`, `0x178`, `0x27c/0x280`, **`0x388`** and **`0x48c/0x490`**. Prior evidence knew `[obj+0x388]` as the per-object inventory-stem field and `[obj+0x490]` as its gate; this is the code that zeroes exactly those two, so the field roles gain a producer rather than only a consumer.

**A relationship is corrected.** `0x14023718` — the address earlier notes called "the load site" — lies **inside `FUN_140233d4`**, which is this class's own **slot 1**. So the path-build, `FUN_140489ec` call and handle store at `[obj+0x10]` are the body of the class's load method, not an unrelated helper. `FUN_140489ec(void*, byte*)` is the generic named-resource container loader: it returns `-1` for a null name and resolves through `FUN_1404bc04`.

**Next precise hop.** The four `0x158..0x164` members are freed as pointers, so some method of this class allocates and fills them from the loaded container, and the availability/quantity/price reader must consume them. The candidate slots are 4 (`0x1402382c`), 5 (`0x14023e44`), 6 (`0x14023aa0`) and 10 (`0x14023f94`) — a bounded set, not a census.

Limits: static only; the vtable boundary comes from surrounding non-pointer data and the exception signature rather than from emitted RTTI; `FUN_140489ec` was read only to its first resolution branch; nothing was implemented, no row is buyable, and the floor stays 116.
<!-- /re-report -->

<!-- re-start {"iteration": 1831, "iteration_id": "Iteration1831", "cycle_id": "RE-C179", "started_utc": "2026-11-07T22:25:41.822475+00:00"} -->

<!-- re-report {"iteration": 1831, "iteration_id": "Iteration1831", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "92a6360d0811ece0b82babe40cafee2cf4732a6ca0d6380d75f78936f458fad2"} -->
Iteration 1831 characterised the inventory container's vtable slots by body, which fixes the container's lifecycle and narrows the row filler to one method.

**Slot 5 closes the handle lifecycle.** `FUN_14023e44` tests `FUN_1404bf8c(DAT_14088df8, *(int*)(param_1+0x10))` and, when nonzero, calls `FUN_1404bb9c(DAT_14088df8, (int*)(param_1+0x10))` and writes `-1` over `[obj+0x10]`. That confirms `[obj+0x10]` **is** the loaded container handle: slot 1 stores it, slot 5 releases it, and the object owns one loaded container at a time. The earlier reading of `[obj+0x10]` therefore has both ends bound now.

**Slot 4 is a consumer-side probe, not the row filler.** `FUN_1402382c` returns immediately unless `*(uint*)(param_1+0x14) & 0x100`, then calls a virtual at `(**(code**)(*DAT_14088dc4 + 0xf8))()` on the global player and resolves the result through the player's bitmap-validated list (count `[0x95b]`, bitmap `[0x95a]`, array `[0x959]`), accepting only an entry with `(*(uint*)(entry+0x14) & 0x3e) == 2` and `*(int*)(entry+0x5a8) == 0`. That looks for a nearby actor in a particular state — proximity logic, not stock projection.

**Slot 6 is the only remaining parse candidate.** `FUN_14023aa0` is `__thiscall(this, param_1, param_2)` with a large frame (`local_548[66]` plus further locals) and byte/string handling. It is the one slot shaped like a table initialiser; its body was not read past the prologue in this bounded query. Slot 10 (`0x14023f94`) produced no decompiled body, and the shared default at `0x1401977c` (slots 3, 7, 8, 9) was not examined.

**Next hop is exact:** read slot 6 in full. If it fills the four pointer members at `0x158..0x164` from the loaded container, then availability, quantity and any price field must live in those members, and the offer/price reader is whichever slot consumes them.

Limits: roles are inferred from decompiled bodies of four slots, with no runtime tracing and no native parity claim; slot 10 and the shared default remain uncharacterised; nothing was implemented, no row is buyable, floor stays 116.
<!-- /re-report -->

<!-- re-start {"iteration": 1832, "iteration_id": "Iteration1832", "cycle_id": "RE-C179", "started_utc": "2026-11-07T22:27:03.160358+00:00"} -->

<!-- re-report {"iteration": 1832, "iteration_id": "Iteration1832", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "f6f73ef143b0ae4ab174b2e03f228630ca9b4e764d957db7627d90252ba26ffb"} -->
Iteration 1832 bound natively what C177 had only joined by convention: the SEF person parser is what initializes the inventory container, gated by that record's `scr_inv`.

**Slot 6 is the person-record parser.** `FUN_14023aa0(this, param_1, param_2)` reads one quoted token and copies `0x42` dwords into `this+0x48` (the name field), advances the record cursor with `FUN_14006778(param_1, &DAT_1408e284)`, and loops until the token stream ends or the next token begins with `}`. At record end it does exactly this:

```c
if (*(char*)((int)this + 0x388) != '\0') {
    FUN_1406ad5a(local_440, "scripts\\inventory\\%s.inv");
    ppuVar4 = FUN_140489ec(DAT_14088df8, local_440);
    *(u32*)((int)this + 0x10) = ppuVar4;
}
FUN_14023180(this);
```

So the container is loaded **per person record**, gated by that record's `scr_inv` at `0x388`, through the packaged template `scripts\inventory\%s.inv`, and the handle lands at `[obj+0x10]` — the very handle slot 5 releases. Non-matching tokens are compared against the literal `literary_name`, confirming this is the person-record field loop rather than an inventory loop.

**This settles the r2 qualification for initialization.** P55's resource identity *and* its initialization are now natively bound: the SEF `scr_inv` drives the `.inv` path through the engine's own template, not a product-side convention. It still does not supply the row projection, availability, quantity, any price field, the funds test, or the debit order.

**The post-load call is not the row reader.** `FUN_14023180(param_1)` resolves a trigger through `DAT_14088e30`, **throws** with `"Can't find trigger %s "` when the lookup returns `-1`, stores `+0x16c` and computes `+0x170` as a virtual result plus a stride-200 derived term, then calls `FUN_14022e28(param_1, param_1+0x178)` and reads the string at `+0x280`. That builds the person/trigger object; it never iterates rows.

**Where the rows must therefore be.** The four pointer members at `0x158..0x164` are still not written in any body read so far, and the `0x490` gate is only zeroed by the constructor. The next hop is the loaded container object itself: its vtable governs how callers iterate rows, so a consumer reading `[obj+0x10]` through it is where availability, quantity and price must be answered.

Limits: static only, no runtime tracing, no native parity; the template text is Ghidra's rendering of the bytes at `0x1408e57c`; nothing implemented and no row is buyable, floor stays 116.
<!-- /re-report -->

<!-- re-start {"iteration": 1833, "iteration_id": "Iteration1833", "cycle_id": "RE-C179", "started_utc": "2026-11-07T22:34:02.190672+00:00"} -->

<!-- re-report {"iteration": 1833, "iteration_id": "Iteration1833", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "203dcc9229202f0109011d1733f91c08ac4d547f2b48f23d0322ca29b4f2a536"} -->
Iteration 1833 established the handle representation, which is the first step r3 named, and it settles a question two prior iterations had guessed at.

**The "handle" is a number.** `FUN_1404bc04(int param_1)` increments a counter at `param_1+8`, allocates a **0x13c (316) byte** object with `FUN_140057cc`, constructs it with that id via `FUN_1404f090(this, id)`, registers it in the manager map at `param_1+0xc` through `FUN_14004d00(map, id, this)`, and **returns the id** — not the object. So the value `FUN_140489ec` hands back, and therefore the value stored at `person+0x10`, is a numeric id that cannot be dereferenced. r3's suspicion was correct, and my earlier remark that the returned object's vtable governs row iteration stays withdrawn.

**The map API is now known in both directions.** Insert is `FUN_14004d00(map at manager+0xc, id, object)`; lookup is `FUN_14004f14(map at manager+0xc, id, &out)`. The existence wrapper `FUN_1404bf8c` calls that lookup with an out-parameter and, as decompiled, returns 0 on both branches — recorded as observed rather than explained, since that is either a stub in this build or a decompiler mis-modelling of the out-value.

**Consequence for the route.** An id must be resolved back to its 316-byte object through `FUN_14004f14` before any row can be read, so the consumer C179 needs is whatever caller resolves `person+0x10` and then reads that object. The 316-byte layout is deliberately not characterised here: no availability, quantity, price field or vtable is claimed.

**r3 step status.** "Complete loader and resolver to establish the handle representation" is done. Remaining: join an actual read of this person's `+0x10` through the manager to a row consumer, then follow that consumer's offer/purchase caller backward to source fields and forward through funds, debit and transfer.

Limits: static only, no runtime tracing, no native parity; nothing implemented, no row buyable, floor stays 116.
<!-- /re-report -->

<!-- re-start {"iteration": 1834, "iteration_id": "Iteration1834", "cycle_id": "RE-C179", "started_utc": "2026-11-07T22:35:10.547799+00:00"} -->

<!-- re-report {"iteration": 1834, "iteration_id": "Iteration1834", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "47091cf00c4726a5ac0f20cb1c0fd546d6a2e86c7f28c055f304412bcae7a507"} -->
Iteration 1834 revealed the layout of the 316-byte object behind the manager id, which completes the "what is the handle" question at the object level.

**The object is a compound container with three interfaces.** `FUN_1404f090(this, id)` installs vtable pointers at `+0` (`0x14092190`), `+8` (`0x1409203c`) and `+0x12C` (`0x14092194`, 300 decimal), stores the manager id at `+4`, and zeroes `+0xC`, `+0x10`, `+0x14`, `+0x18`, `+0x1C`, `+0x20`, `+0x24`, the byte at `+0x28`, and `+0x130`, `+0x134`, `+0x138`.

**What that settles and what it does not.** Together with 1833 this answers the r3 question at both levels: `person+0x10` holds a numeric id, and the id resolves through `FUN_14004f14(map at manager+0xc, id, &out)` to this 316-byte compound object carrying the id at `+4`. It does **not** say which of the three interfaces carries inventory rows, and it asserts no row record layout, availability, quantity, price field, funds test or debit order. The interface roles are explicitly unclaimed because their method sets were not read.

**Next precise hop.** Dump the three interface tables and read their slot bodies to find which one iterates rows; that interface's consumers are where availability, quantity and price must be answered.

Limits: static only, no runtime tracing, no native parity; the three pointers are observed install sites, not characterised method sets; nothing implemented and no row is buyable, floor stays 116.
<!-- /re-report -->

<!-- re-start {"iteration": 1835, "iteration_id": "Iteration1835", "cycle_id": "RE-C179", "started_utc": "2026-11-07T22:36:07.763950+00:00"} -->

<!-- re-report {"iteration": 1835, "iteration_id": "Iteration1835", "cycle_id": "RE-C179", "outcome": "research-only", "body_sha256": "302ff7c9135e8601a927d0e91c049ed6a4d90a7d925963d5a210c4ceefc61d4b"} -->
Iteration 1835 read the container's three pointer targets directly from the image, and corrected one of them.

**Two real interfaces, not three.** `0x14092190` (object `+0`) has distinct methods at `+0x00` (`0x1404f40c`) and `+0x04` (`0x1404f3ec`), a run of zeros, then a shared default `0x1404f701` with `0x1404f696` among it. `0x14092194` (object `+0x12C`) begins with the same `0x1404f3ec`, repeats the default `0x1404f701` six times, and adds `0x1404f696` and a distinct final `0x1404f688` — so the two interfaces are views over one implementation.

**`+8` is not an interface.** The target `0x1409203c` decodes as little-endian ASCII: `Inde` `x er` `ror ` `- Ou` `t of` ` bou` `ndar` `ies` — **"Index error - Out of boundaries"**. It is a bounds-error message, and `0x1404c290` is simply the code preceding that string in the image. This corrects iteration 1834's "three interfaces" reading: the object installs two interfaces and one error-string pointer, which is itself informative about how row indexing fails.

**Where the cycle stands.** Bound natively: the SEF record's `scr_inv` at `0x388` drives `scripts\inventory\%s.inv` through the engine's own template; the loaded value is a numeric id from the manager counter resolving through `FUN_14004f14(map at manager+0xc, id, &out)` to a 316-byte object with the id at `+4`, two interfaces at `+0` and `+0x12C`, the bounds-error string at `+8`, and a release path that writes `-1`. Still unbound: which interface method iterates rows and the row layout, availability and quantity, any price field with its derivation and inputs, the Hero funds test, and the ownership-transfer/debit order with its failure behaviour.

With the final substantive start consumed, the chain does not yet produce complete source-supported stock, quantity, price, funds and admission inputs, so no row was made buyable, nothing was implemented and the floor stays 116.

Limits: static image read only; the method bodies behind the two interfaces are not characterised, so neither is asserted to carry rows or prices; the string decode is unambiguous over the visible 24 bytes.
<!-- /re-report -->
