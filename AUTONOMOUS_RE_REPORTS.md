<!-- re-reports {"cycle_id":"RE-C347","revision":6,"review_baseline":2232,"N":1} -->

# Active autonomous RE iteration reports

RE-C347 r6/G4/N1 — Trace the map-close callback to authored Vega admission; play earned Konal only through that admission.
Cycle baseline 2227; review baseline 2232; next 2233; review before 2234. Starts 2228–2232 remain counted.
The closed C346 reports are archived verbatim in `reviews/archive/RE-C346/iteration-reports.md`.

<!-- re-start {"iteration": 2228, "iteration_id": "Iteration2228", "cycle_id": "RE-C347", "started_utc": "2026-11-21T12:38:42.673736+00:00"} -->

<!-- re-report {"iteration": 2228, "iteration_id": "Iteration2228", "cycle_id": "RE-C347", "outcome": "partial", "body_sha256": "6768d33c9355671e9e72ced14eb3afe4daf75ea3171aeefc11d13e548a3ce417"} -->
RE-C347 r1 iteration2228 PARTIAL (PORT_ONLY). Ordinary paid2 CLI took offered13510 choice13508; page13509 offered only12782, which closed with L11_Turbern_King_povtor=1.0 and reopened13503. This is the no-advance rejection control, not the amulet advancement. Source binding found the first distinct gate at Konal P569: l14_1 placement55,154 member scripts\dialogs\scen1\l14.p569_invisible_mage.d569.age.cs; page16099 offers only[16101,777] by default and adds reply16110 when L06_MarvCapital_s1_GetAmulet=41. Selecting16110 emits page634, writes L06=42.0, records StageComplete(never,never_8)/StageEnable(never,never_9), closes, and reopens page9947 asking for hydra iron and the King's nail clippings. The same script contains the later QST_1_0_123/QST_1_0_96 transfer and L06=43 branch, not reached. However no ordinary transition into l14_1 was bound: from paid2/l10_2_1 the packaged loadarea exits are only L21_2/L10_2 and there is no globalmap exit; CLI travel l14_1 tg_exit_GM.scr refused (walk mode supports ... not l14_1). The Konal probe therefore used only L06/L11 overrides and does not claim paid owner consumption. During the ordinary repeat owner812x995+532x1, P543 MON5, L06=41 and the two ordered requests remained; only L11 changed; paid2 bytes matched. Tests: palace8 OK27.225s; final101 OK68.383s. Artifacts c347-repeat SHA0181cc65, CLI SHA74ce2a08, Konal gate SHAb1d055ec, source-bind SHAaeac0c95; evidence/product-iteration-2228.json; validator failures0. No product code changed. Limits: no l14_1 entry/global-map selection, reagent producers unbound, no item transfer/amulet/quest/native/graphical claim; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2229, "iteration_id": "Iteration2229", "cycle_id": "RE-C347", "started_utc": "2026-11-21T12:55:42.515944+00:00"} -->

<!-- re-report {"iteration": 2229, "iteration_id": "Iteration2229", "cycle_id": "RE-C347", "outcome": "partial", "body_sha256": "0b5bdcaa27d9a303ddf35355a122acad98a1c99d1bce0446b932c81c25ba90fd"} -->
RE-C347 r2 iteration2229 PARTIAL (PORT_ONLY). Ordinary paid2 CLI returned l10_2_1→L10_2_e_L10_2_1 at1959,2739, l10_2→L10_1_e_L10_2 at0,2450, and then refused l10_1 tg_exit_GM.scr at2765,1897 with "expected one packaged outgoing exit script ... found 0". Source joins: l10_1 SEF row L10_1_T3_GM is an active transition with script tg_exit_GM.scr; its OnHover is only result=RS_GlobalMap() with no destination argument. l10_1 has nine loadarea exits, none to L14_1, and one globalmap exit tg_exit_GM.scr. The trigger domain is active (84200 pixels; representative2765,1897; trigger_3.csx). scripts\globalmap\gm_colors.ini contains loc 27 182 142 "L14_1" 554 1007 // вега, and l14_1 SEF has GM entry14,202, but no native destination-selection/availability consumer or admitted load was bound. No product code changed. paid2 bytes matched; no owner/item/quest/dialogue mutation. Tests: focused GM boundary OK5.886s; final102 tests OK74.353s. Artifacts c347-r2-gm SHAd26dc7df, CLI SHA3ffd6cbb, route-bind SHAb9599c9d; evidence/product-iteration-2229.json; validator failures0. Limits: missing global-map selection/load consumer; Konal ordinary play, reagent producers, item/amulet/quest and native/graphical parity not established; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2230, "iteration_id": "Iteration2230", "cycle_id": "RE-C347", "started_utc": "2026-11-21T13:44:13.067610+00:00"} -->

<!-- re-report {"iteration": 2230, "iteration_id": "Iteration2230", "cycle_id": "RE-C347", "outcome": "partial", "body_sha256": "7e5a2ede25c95328dce2fb3d2046fef05a7e5b0c8d01abafd1b24413bdedb339"} -->
## RE-C347 r3 / Iteration 2230 — PARTIAL (late begin disclosed)

Assignment: trace the native `scripts\globalmap\gm_colors.ini` reader from the selected Vega row through the eligibility check and the committed dispatch to `l14_1:GM`; use a positive control through the same reader; play Konal ordinarily only if the chain is fully bound.

### Bound native chain

- **Reader**: Client.dll `0x120bab6c` constructs the global-map object and calls `0x120b4b20`; `0x120b85e8` parses `gm_colors.ini`. The same function handles `no_way_zone`, `region`, `loc`, `crime_zone` and `sub_loc`, stores `color -> packed(region<<24 | type<<16 | ordinal)` at `this+0x193d0`, and stores location-name to GM `(x,y)` at `this+0x19420`.
- **Vega row**: `loc 27 182 142 "L14_1" 554 1007 // вега`, with `sub_loc "L14_2"` and `sub_loc "L14_3"`, traverses the `loc` branch. Positive control `loc 79 248 77 "L1_1" 173 274` traverses the same branch.
- **Eligibility**: Client.dll `0x120b6b3c` builds `<location>_state` and reads it through the engine's `+0xd0` getter to the server variable API. A value equal to `0.0` (constant at `0x12131488`) blocks arrival. `zlato_vars.scr` declares `L14_1_state 1` and `L1_1_state 1`; both pass the recovered gate.
- **Destination handoff**: on arrival, Client writes the selected location through the engine request object's vtable `+0x18` (`GoldenLand.exe 0x425934`), which copies the string to request-object `+0xc`. It also calls the `+0x14`, `+0x3c`, `+0x20` setters.

### First unbound link

No consumer of request-object `+0xc` was located. The earlier suspicion that Server API `+0xc` was the load dispatch is corrected: `0x1405cbc4` consumes a timer pointer (`0x14007cc4` returns the first dword), then `0x1402a2a4` formats `map %s` / `load_area %s` from the server's current-level buffer `DAT_1408fc1c`. That is a per-frame/current-level path, not a destination argument. `GoldenLand.exe 0x4184ac` is likewise the per-frame level-manager update taking a timer. The console `transition` command `0x1400e0fc` formats `WD_LoadArea("%s","GM")` but is a separate console route, not evidence of map admission.

Therefore no ordinary `l14_1:GM` admission, no Konal play, and no item/quest/amulet exchange is claimed. The CLI refusal from r2 is not reinterpreted as proof of absence.

### Changes and limits

- No product code changed.
- Tooling: `tools/ghidra/run_readonly_project_copy.py` now permits `CreateAndDump.java`, used for the EXE setter and frame-update decompiles.
- Native modules remained immutable; disposable Ghidra project copies reported `cleanup_verified: true` and unchanged per-file hashes.
- Paid2 journey bytes were not modified by this static iteration.
- `PORT_ONLY`; first unbound link is the request-object `+0xc` consumer / committed `l14_1:GM` load. Reagent producers remain unbound; optimization `UNMEASURED`.
- Late begin: substantive analysis preceded the durable `begin` for 2230; disclosed in evidence `late_begin`.

### Artifacts

- `runs/iteration2230-c347-r3/gm-native-chain.json` sha256 `58543a1150d6df28254039b67bff76f581ca705d5b0300eb81b147c2130674a4`
- `runs/iteration2230-gm-colors-parsers2/query-console.log` sha256 `efa522534b5dec76014ec1787cd7cc0cde70fe98b8f504bc17d4d49c290c7390`
- `runs/iteration2230-map-arrival-handler/query-console.log` sha256 `33a1c9c6b5a1ba3bdd19b6fade988f85c8b500bc41660fe8e337cc1a0a6b06ba`
- `runs/iteration2230-exe-dispatch-bind/query-console.log` sha256 `4ee9359c0087076f42e5772e74f1532f8dc7dce845c52e95fcbdaf946ce6d267`
- Module sha256: Client.dll `fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16`; Server.dll `418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837`; GoldenLand.exe `7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff`.
- `gm_colors.ini` sha256 `ef5bc63294a09530f3b4e2428b8fb5bd8340dd9fd6cda6522ed4cf48b9c17c5c`; `zlato_vars.scr` sha256 `4bf64fd7d3b68cc4dcabf05d564cd986a3d26c59825d8f0257c2848a24f0e726`.
- Paid2 `runs/c255-acq-20261121T000948Z-13404-338000/c342-shots/c342-paid2.journey` sha256 `81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d`.
<!-- /re-report -->

<!-- re-start {"iteration": 2231, "iteration_id": "Iteration2231", "cycle_id": "RE-C347", "started_utc": "2026-11-21T13:58:03.469961+00:00"} -->

<!-- re-report {"iteration": 2231, "iteration_id": "Iteration2231", "cycle_id": "RE-C347", "outcome": "partial", "body_sha256": "335cef6a96cad5f2a23f5eafda44182896eeaf20393f43eeb7f6c6b94b5cac6a"} -->
## RE-C347 r4 / Iteration 2231 — PARTIAL

Assignment: bind the Vega request at receiver `+0xc` to the committed `l14_1:GM` load and exact GM entry; play earned Konal only through that admission.

### Bound

- `GoldenLand.exe 0x41de24` registers `load_area` -> `0x41d828` (string `0x483444`) and `map` -> `0x41d86c` (string `0x483424`).
- Both handlers call `FUN_00402354(DAT_00469b7c, arg)` then `FUN_00418600(level_manager, 0)`. They differ only in the cvar at `DAT_00469c38+0x8c`: `map` writes 0, `load_area` writes 1.
- `0x418600` is the committed level-manager start. The exact `levels\lvl\l14_1.lvl` resource exists (293400 bytes, sha256 `a0d8b51274bbabc9ad8f37eb1efec7869762b6c63e43f010aaaeb9d58d4f062e`), with SEF GM entry `14,202`.
- Positive control: `levels\lvl\l1_1.lvl` exists (311939 bytes, sha256 `a5fc29cd6cbe618a9cbf66fb52a1c3b77b2a9dafc9550cb6d8885ca72f63ce65`) and shares the same handler/start path.
- Server `0x1403ff1c` (`WD_LoadArea`) formats `"map %s"` and executes the EXE `map` command; Server `0x1402a2a4` is the current-level map/load_area path, not the Client request consumer.

### First unbound link

The consumer of the Client engine request object `+0xc` (written by `0x425934`) that chooses `map` vs `load_area` and passes the selected `L14_1` string was not located. The command handlers and level start are bound; the request-to-command join is not. No `l14_1:GM` admission, earned Konal play, reagent producer, exchange, amulet or quest install is claimed.

### Limits

- No product code changed.
- No product regression suite was required; static queries used read-only disposable Ghidra project copies with `cleanup_verified: true`.
- Paid2 bytes were not modified (`81e689c3…`).
- `PORT_ONLY`; first unbound link is the request-object `+0xc` consumer / map-vs-load_area argument pass. Reagent producers remain unbound; optimization `UNMEASURED`.

### Artifacts

- `runs/iteration2231-c347-r4/loadarea-chain.json` sha256 `4c1e60228a24d7fc3f93ececcb939b91974a77370709552acaa55ee5e0f404ba`
- `runs/iteration2231-exe-map-handler/query-console.log` sha256 `4319c17ec9c26e4403d6de92d9aeeffcd8275904e01429926ff1e77f69653aa9`
- `runs/iteration2230-exe-loadarea-handler/query-console.log` sha256 `330bc93524030a9e383911acf82413ee79217f2b40850d34535ce284c50a1f35`
- `runs/iteration2230-exe-loadarea-start/query-console.log` sha256 `d9a95d22b9ddcbe1b9787c749eec95d7e6271deb6310cc45fdf7d1e0b2f5998b`
- Paid2 `runs/c255-acq-20261121T000948Z-13404-338000/c342-shots/c342-paid2.journey` sha256 `81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d`
<!-- /re-report -->

<!-- re-start {"iteration": 2232, "iteration_id": "Iteration2232", "cycle_id": "RE-C347", "started_utc": "2026-11-21T14:07:23.931684+00:00"} -->

<!-- re-report {"iteration": 2232, "iteration_id": "Iteration2232", "cycle_id": "RE-C347", "outcome": "partial", "body_sha256": "9339a8c47a30f1ab775aa2305626cafec8424f60f8d4f098ef70f22326d10407"} -->
## RE-C347 r5 / Iteration 2232 — PARTIAL

Assignment: trace the installed request slots and the three named level-name caller arguments to committed `l14_1:GM`; play earned Konal only through that admission.

### Bound / enumerated

- The engine request object is created by `GoldenLand.exe 0x42ca7c` at `0x469d5c` and stored at engine `+0xac`; its vtable is `0x484620`.
- Slots: `+0x18` setter writes the destination at `+0xc`; `+0x24` getter returns `+0xc`; `+0x28` count; `+0x34` returns `+0x974`; `+0x20` copies 32 bytes to `+0x954`; `+0x1c` appends a string to list `+0x114`; `+0x3c` clears.
- Slot `+0x24` has only its vtable installation at `0x484644`; no code caller was found.
- No reader of request-object `+0xc` was found in Client.dll or GoldenLand.exe. Map selection writes the request and sets map state 3.
- The three level-name callers (`0x42ca7c` startup, `0x41d618` level dialog, `0x402460` descriptor constructor) call `0x402354` but do not read request `+0xc`.

### First unbound link

The packet/queue send or dispatch that consumes request `+0xc` and joins the selected `L14_1` string to `map`/`load_area` remains unlocated. No `l14_1:GM` admission, earned Konal play, reagent producer, exchange, amulet or quest install is claimed.

### Limits

- No product code changed; paid2 unchanged (`81e689c3…`).
- Static read-only Ghidra project copies with `cleanup_verified: true`; no product regression suite required.
- `PORT_ONLY`; first unbound is the request `+0xc` packet/queue dispatch. Optimization `UNMEASURED`.

### Artifacts

- `runs/iteration2232-c347-r5/request-slots.json` sha256 `635ce241ad70085468ef54f4306f680a3c3f4c502d61ba0bea84f3c4865f175f`
- `runs/iteration2232-request-getter-callers/query-console.log` sha256 `57e6fbbd31c2feb338658de43c71c0f192bccf9348631aeac89bf5afedb91038`
- `runs/iteration2232-level-name-callers2/query-console.log` sha256 `d3ce99d5a84d479ebb8f685604229f5fcd9f04345233157cf0636acedc568b04`
- `runs/iteration2231-exe-map-handler/query-console.log` sha256 `4319c17ec9c26e4403d6de92d9aeeffcd8275904e01429926ff1e77f69653aa9`
- Paid2 `runs/c255-acq-20261121T000948Z-13404-338000/c342-shots/c342-paid2.journey` sha256 `81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d`
<!-- /re-report -->

<!-- re-start {"iteration": 2233, "iteration_id": "Iteration2233", "cycle_id": "RE-C347", "started_utc": "2026-11-21T14:16:04.198573+00:00"} -->

<!-- re-report {"iteration": 2233, "iteration_id": "Iteration2233", "cycle_id": "RE-C347", "outcome": "partial", "body_sha256": "6f3e816ba3d91448b3502a0bdf11e0050a82aa00693f900dec9a0a3fd996854e"} -->
## RE-C347 r6 / Iteration 2233 — PARTIAL

Assignment: trace the Client map-close callback `0x120ba1e8` through `DAT_12110954` vtable `+8` and its immediate host continuation; a UI-mode switch alone is not admission.

### Traced

- Client `0x120ba1e8` state 1/3 calls `FUN_120b974c`, the always-true `FUN_120e65b4`, map cleanup `FUN_120b9d1c`, then `DAT_12110954` vtable `+8(0xc,-1)`.
- `DAT_12110954` is reassigned at Client `0x120cb0eb` to a 0x2c-byte object created by `FUN_1203dd74` with vtable `0x121261b4`. The earlier GetClientAPI `engine+0x94` value is not the runtime host object.
- Vtable `+8` = `0x1203dd20`. It looks up 16-bit key `0xc` in the container at object `+4`, stores the key at object `+0xc`, and returns. It does not take a level string, call `map`/`load_area`, or start the level manager.
- Host continuation `0x1203bfb8` calls the map close/render, then `0x120cc260` (debug overlay) and render commit; `0x120864bc` is a multiplayer menu initializer. No level transition.

### Result

The map-close callback is a UI action-table lookup, not admission. The packet/queue dispatch consuming the selected request `+0xc` string remains unlocated. No `l14_1:GM` admission, earned Konal play, reagent producer, exchange, amulet or quest install is claimed.

### Limits

- No product code changed; paid2 unchanged (`81e689c3…`).
- Static read-only Ghidra project copies; no product regression suite required.
- `PORT_ONLY`; first unbound is the request `+0xc` packet/queue dispatch. Optimization `UNMEASURED`.

### Artifacts

- `runs/iteration2233-c347-r6/map-close.json` sha256 `b1f98509287fa3434f01c24315d646e7c310427a6dc7405aec9bbb4fb58d6496`
- `runs/iteration2233-host-slot8-client/query-console.log` sha256 `51218397387480ea484da991b2432970195f942ea21776b351c1b762cfd894f6`
- `runs/iteration2233-host-continuation/query-console.log` sha256 `770ed9d9eee50cc11f833d18fd742306a7db4a35d9e1069db056b16669a46aac`
- `runs/iteration2233-client-host-ctor/query-console.log` sha256 `141bab7024f3ceaf89841a7cd70be27f9d565ae0014ca9733495aa78390d914d`
- Paid2 `runs/c255-acq-20261121T000948Z-13404-338000/c342-shots/c342-paid2.journey` sha256 `81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d`
<!-- /re-report -->
