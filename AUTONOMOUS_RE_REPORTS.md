<!-- re-reports {"cycle_id":"RE-C352","revision":3,"review_baseline":2240,"N":2} -->

# Active autonomous RE iteration reports

RE-C352 r3/G3/N2 — One source-bound P55 purchase in the ordinary walking consumer.
Cycle baseline 2238; review baseline 2240; next 2241; review by 2242/before 2243.
The research-only starts/reports 2239–2240 are retained. Closed C351 reports: `reviews/archive/RE-C351/iteration-reports.md`.

<!-- re-start {"iteration": 2239, "iteration_id": "Iteration2239", "cycle_id": "RE-C352", "started_utc": "2026-11-21T16:28:51.295865+00:00"} -->

<!-- re-report {"iteration": 2239, "iteration_id": "Iteration2239", "cycle_id": "RE-C352", "outcome": "research-only", "body_sha256": "36161d365d74ca614fa42bfe1de5208eee31f6be3ce7c686b1e97c754805e95a"} -->
## RE-C352 r1 / Iteration 2239 — RESEARCH-ONLY (PORT_ONLY)

### Result

No purchase was implemented. The exact P55 offer and preview are bounded, but the first required transaction join remains unbound.

### Observed

- `L2_1.P55_Korchma_Trader1` page11654 offers4293 and closes to a `trade_panel_requested` placed close with empty item/party/audio/deferred/state effect lists.
- The person-bound preview is `inv009_armor_trader`, 417 rows. First row `MON_1_0_1` raw `[1,10,100,500,1000]`; last row `MAT_1_15_1` raw `[1,100,10,1,6]`. Row fields are only id/reference/name/description/raw_numbers.
- `.inv` header keys are only `regenerate_chance`, `chance_decrease`, `quantity_decrease`; all 417 rows are five-number tuples. No price, currency, stock or availability field is parsed.
- Owner object, committed overrides and script ledger are unchanged by the read-only preview.
- Prior native evidence: `0x14041558` guards, calls `0x14028404`, writes `DAT_14088DE8+0x5528=1`, and reads no inventory/quantity/price. Authored dialogue has 37 panel calls and zero Add/Remove trade commands.

### First unbound join

Native trade-window stock/availability projection, price/currency derivation, Hero funds test, debit/transfer commit and refreshed merchant stock. Implementing a quote or purchase would invent unsupported semantics.

### Verification

- Focused P55 boundary/preview tests: 2 tests OK 3.818s.
- Evidence validator: 0 failures.

### Limits

`PORT_ONLY`. No purchase, stock, price, currency, funds, transaction, native/captured parity or installed quest. Optimization UNMEASURED.

### Artifacts

- `runs/iteration2239-c352/p55-boundary.json` sha256 `9b58c097e03601adeeabb56a43dd2babd99e67c9cc0cd2fd038e4815be309d3f`
- `runs/iteration2239-c352/p55-test.log` sha256 `1aad14c0efe36634ad765b86f25134c7bb8f7823ac24c6058fe23868cf7dfd8c`
<!-- /re-report -->

<!-- re-start {"iteration": 2240, "iteration_id": "Iteration2240", "cycle_id": "RE-C352", "started_utc": "2026-11-21T16:41:38.871105+00:00"} -->

<!-- re-report {"iteration": 2240, "iteration_id": "Iteration2240", "cycle_id": "RE-C352", "outcome": "research-only", "body_sha256": "fa63bd0d5a66c82d48714edec3a6a67b6f9d364b1620b924a20ec9b09a29b8d9"} -->
## RE-C352 r2 / Iteration 2240 — RESEARCH-ONLY (PORT_ONLY)

### Result

The Client trade panel's authored construction and first merchant-stock row source are now statically bound. No quote or purchase was implemented because the item-record price/quantity provenance and the server stock/funds/debit/transfer join remain unbound.

### Observed

- Client.dll `0x120708e0` constructs the trade panel and pushes string VA `0x121296d0`, byte-identical to `scripts\UI\trade.scr`; it creates UI children and calls `0x1203f95c`.
- Generic selected-person projection `0x1203d774..0x1203d7aa` stores selected object `+0x10/+0xc` and globals `+0x66c/+0x6f8/+0x6fc` into panel `+0x190/+0x194/+0x1a0/+0x1a4/+0x1a8`. Runtime association to P55 is not proven.
- First stock-row builder `0x1206fbc0` reads panel `+0x190`, resolves it through `0x120a4b24`, walks container count `+0x10` and active bitmap `+0x14`, and resolves rows through `0x120a5e90/0x120a5f60`. Sibling builders use panel `+0x194/+0x198/+0x1a4/+0x1a8`.
- Quote helper `0x1206e8d0` reads item `+0x10/+0xb4/+0xb0`, modifier count `+0x74`/array `+0x78`, skill source `0x12110f28` and global `0x12106bc0+0x8c`; constants are `0.0025`, `0.75`, `0.85`, `-1.0`, `2.5`, `-0.1`, `1.0`. This is a Client price/quantity computation, not yet joined to packaged `.itm` fields.

### First unbound join

The Client item record `+0xb4` and `+0x10` price/quantity semantics are not joined to a packaged `.itm` field or the Server item loader. Server-side stock authority, funds test, debit/transfer and refresh remain unbound. A quote or purchase would still invent semantics.

### Verification

- `runs/iteration2240-c352/reproduce.py` rechecks section-mapped bytes, the constructor string, panel stores, first row builder and quote helper; it asserts the exact item-field reads and constants.
- Prior P55 boundary/preview tests: 2 OK3.818s.
- Evidence validator: 0 failures.

### Limits

Static section-mapped disassembly only. No runtime trade panel, P55 panel association, stock, price, currency, funds, purchase, transaction, native/captured parity or installed quest. `PORT_ONLY`; optimization UNMEASURED.

### Artifacts

- `runs/iteration2240-c352/client-trade-panel.json` sha256 `8b775210bdd282e3b401f9858355767470bc9d439612e139f6733abc76caae14`
- `runs/iteration2240-c352/reproduce.py` sha256 `787b00eb78d88f96230221ae2b817404a20e8569a967fec7ec8127420a28e453`
<!-- /re-report -->

<!-- re-start {"iteration": 2241, "iteration_id": "Iteration2241", "cycle_id": "RE-C352", "started_utc": "2026-11-21T16:51:50.681845+00:00"} -->

<!-- re-report {"iteration": 2241, "iteration_id": "Iteration2241", "cycle_id": "RE-C352", "outcome": "research-only", "body_sha256": "d253cf56d142edf8963fa6a99eab9651ed95426565232566260754334d50ce48"} -->
## RE-C352 r3 / Iteration 2241 — RESEARCH-ONLY (PORT_ONLY)

### Result

The panel `+0x190` row source now resolves through explicit container maps. No quote or purchase was implemented; the writer of those maps and the P55 `.inv` projection remain unbound.

### Observed

- `0x1203d774..0x1203d7aa` stores selected entry `+0x10` into panel `+0x190` and selected entry `+0xc` into panel `+0x1a0`.
- `0x120a4b24` adds 8 to the container object and resolves the panel id through map helper `0x12003a1c`.
- `0x120a5e90` maps an active index to `[container+0xc][index]` and checks the global active bitmap at `0x12110edc+0x18/+0x1c`.
- `0x120a5f60` scans `[container+0xc]` for the record id and returns `[container+0x14][id]`.
- `0x1206fbc0` walks panel `+0x190`, container count `+0x10`, bitmap `+0x14`, then those two helpers per row.

### First unbound join

Who writes the selected trade-container `+0xc/+0x14` maps, how P55 `.inv` definition rows are projected into them, and the server stock/funds/debit/transfer authority remain unbound. No store or map is fabricated from packaged rows.

### Verification

- `runs/iteration2241-c352/reproduce.py` rechecks section-mapped bytes and asserts the panel stores, map helper, index array, record array and row builder.
- Prior P55 boundary/preview tests: 2 OK3.818s.
- Evidence validator: 0 failures.

### Limits

Static section-mapped disassembly only. No runtime P55 association, stock, row authority, price, funds, debit/transfer, purchase, native parity or installed quest. `PORT_ONLY`; optimization UNMEASURED.

### Artifacts

- `runs/iteration2241-c352/row-provenance.json` sha256 `421727c246e80319616a58d5df8a919972824f95a1252d66bc54b7d8637c728c`
- `runs/iteration2241-c352/reproduce.py` sha256 `15e5abae773b0da6bae61c89ab2e9fd10ee8a78944676f9268a1006418fed1fd`
<!-- /re-report -->
