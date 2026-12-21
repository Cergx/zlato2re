<!-- re-reports {"cycle_id":"RE-C621","revision":2,"review_baseline":2814,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2811, "iteration_id": "Iteration2811", "cycle_id": "RE-C621", "started_utc": "2026-12-21T06:06:05.329069+00:00"} -->

<!-- re-report {"iteration": 2811, "iteration_id": "Iteration2811", "cycle_id": "RE-C621", "outcome": "completed", "body_sha256": "8de94812c36eeefc9de3ca857b2342ac64ee229f24ac1754fccb61bfd452f9ea"} -->
## Iteration2811 (RE-C621 r1/G3): anchored static census - first pass

- FUN_14007e20: sheet cache reload - copies 0x47 dwords from a vtable-provided
  sheet block into this+0x50, then calls slots +0xc/+0x10; provider unresolved,
  no compares.
- FUN_14050dd0: status/ctx record merge over actor+0x110c (count +0x14f4) with a
  bitmask filter - container source is the status list, not worn/backpack.
- FUN_14007fb0: modifier manager filtering by id over mask sets; no direct
  level or con-word compare in the decompiled C (offsets behind pointers).
- No aggregation reader identified yet; no classified path reproduces the
  retained readouts. Next anchors: FUN_1400d610 and the getter family,
  FUN_1403210c (loader), FUN_1401ec40 (worn serializer).
- No load, no port change. evidence/rl5-c621-anchored-census-first-pass-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2812, "iteration_id": "Iteration2812", "cycle_id": "RE-C621", "started_utc": "2026-12-21T06:06:56.319361+00:00"} -->

<!-- re-report {"iteration": 2812, "iteration_id": "Iteration2812", "cycle_id": "RE-C621", "outcome": "completed", "body_sha256": "f36ed37800638f61884c96fd0af345541068ef0ebc610bd324f2a55e8ca06f0d"} -->
## Iteration2812 (RE-C621 r1/G3): constitution getter anchors the aggregation

- FUN_1400d610 = displayed-constitution getter: cached sheet dword this+0x54
  (from FUN_14007e20's 0x47-dword cache) + modifier id 7 via FUN_14007fb0,
  rounded and clamped to DAT_1407fb64+0x8c. The aggregation is therefore the
  modifier manager's id-filtered record set.
- FUN_1403210c (save loader, Saves/slot_%d.sav) and FUN_1401ec40 (serializer of
  this+0x4c/0x658/0x1528 fields) are not aggregation readers on this reading.
- Still unlocated: which container (worn, backpack, or other) populates the
  modifier records. Next: CallersOf FUN_14007fb0 and the record source.
- No load, no port change.
- evidence/rl5-c621-constitution-getter-anchor-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2813, "iteration_id": "Iteration2813", "cycle_id": "RE-C621", "started_utc": "2026-12-21T06:08:30.983310+00:00"} -->

<!-- re-report {"iteration": 2813, "iteration_id": "Iteration2813", "cycle_id": "RE-C621", "outcome": "completed", "body_sha256": "f807f012d2823f3669fa2c4dd894fb6b067f628bf93637cd8fbd8650ca17342f"} -->
## Iteration2813 (RE-C621 r1/G3): the modifier predicate

- CallersOf FUN_14007fb0: a large getter family (FUN_1400c0ac/304/3b0/458,
  FUN_1400d3d8/458/4c0/540/5a8/610/678/6e0, FUN_1400a4f8/6b4/870,
  FUN_1400ba54/bb04/bbf4/bde0, ...).
- FUN_1400dec0 = per-record admission predicate: flag bits at record+8 (bits 2/4
  compare ctx+0x3c to float constants; bit 8 enables a packed nibble window from
  record+0xc evaluated against ctx+0x2c/+0x30; bit 0x200 rejects). It is a
  flag-and-window check, not a con word or bare level compare.
- Unbound: the operand semantics (the nibble fields are 4-bit while the inferred
  thresholds are 19/20, so scaling or other quantities are involved), the ctx
  identity, and the container that appends records.
- No load, no port change.
- evidence/rl5-c621-modifier-predicate-anchor-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2814, "iteration_id": "Iteration2814", "cycle_id": "RE-C621", "started_utc": "2026-12-21T06:10:18.994431+00:00"} -->

<!-- re-report {"iteration": 2814, "iteration_id": "Iteration2814", "cycle_id": "RE-C621", "outcome": "completed", "body_sha256": "5356ca9d4f7a3e3185def5c0b28d0ddeb2b369efa8c706cf5c8decaddd558bfe"} -->
## Iteration2814 (RE-C621 r1/G3): the predicate's context is the sheet object

- ListingAt FUN_1400d5a8 (willpower getter, id 8): PUSH float(cached +0x5c),
  PUSH id 8, ECX=this, CALL FUN_14007fb0 - the hidden context is the sheet
  object itself.
- So FUN_1400dec0 compares the record's packed 4-bit window (record+0xc) with
  sheet-object +0x2c/+0x30 and checks flags against +0x3c. With 4-bit window
  fields against inferred thresholds 19/20, either those fields hold scaled
  quantities or the level dependence lives outside this predicate - unbound.
- No classified path reproduces the retained readouts yet; the anchored census
  is negative so far in its executed scope. The C621 review is due after this
  start.
- No load, no port change.
- evidence/rl5-c621-call-site-context-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2815, "iteration_id": "Iteration2815", "cycle_id": "RE-C621", "started_utc": "2026-12-21T06:15:49.436013+00:00"} -->

<!-- re-report {"iteration": 2815, "iteration_id": "Iteration2815", "cycle_id": "RE-C621", "outcome": "completed", "body_sha256": "9a3674483bd8aba917e55dc75102742bd615a0e5d0d6a44f87fa96ff2284c0d3"} -->
## Iteration2815 (RE-C621 r2/G3): A1 partial - operand constants

- The predicate's float globals are 1.0f (_DAT_1408dc68) and 0.0f
  (_DAT_1408dc64): flag bits 2/4 require sheet-object +0x3c to equal them, so
  +0x3c is a float state, not a level.
- FindDispRefs 0x3c over Server.dll: five stack references in unrelated
  functions, none in the predicate or getters - the field is reached in a form
  the census does not match: open, not a negative.
- A1 incomplete: +0x2c/+0x30 and the +0x3c writers unbound; A2 (appender) and
  A3 (provider) not started; replay gate not reached.
- No load, no port change.
- evidence/rl5-c621-operand-constants-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2816, "iteration_id": "Iteration2816", "cycle_id": "RE-C621", "started_utc": "2026-12-21T06:17:17.327388+00:00"} -->

<!-- re-report {"iteration": 2816, "iteration_id": "Iteration2816", "cycle_id": "RE-C621", "outcome": "completed", "body_sha256": "da76a96854dc66793b30fd5bd081b97822319f766f04a84d3a21ecfde3c951d3"} -->
## Iteration2816 (RE-C621 r2/G3): the record container is bound (A2 in progress)

- FUN_14007fb0 reads the sheet object as: array base +0x44, count +0x48, active
  bitmask +0x4c; records stride 0x14, record[0] = modifier id, admitted via
  FUN_1400dec0.
- 0x44 has 371 references in Server.dll; write-shaped hits in FUN_140017e0 look
  like a generic container helper, not the sheet appender.
- XrefDump of the getter yields only code calls (no analysed vtable), so the
  class constructor is not reached that way.
- Still unbound: the appender, +0x2c/+0x30, the cache provider; no offline
  replay yet.
- No load, no port change.
- evidence/rl5-c621-record-container-bound-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2817, "iteration_id": "Iteration2817", "cycle_id": "RE-C621", "started_utc": "2026-12-21T06:19:07.135015+00:00"} -->

<!-- re-report {"iteration": 2817, "iteration_id": "Iteration2817", "cycle_id": "RE-C621", "outcome": "completed", "body_sha256": "b2448a984211d215234710fba1def73fc80656e6575ceab4558fa7697fb339cb"} -->
## Iteration2817 (RE-C621 r2/G3): operand census not class-anchored

- FindDispRefs 0x2c/0x30 peak at FUN_1400ffd4 (28 each) and FUN_14008b78 (18).
- FUN_1400ffd4 dereferences +0x48 as a pointer twice, while the sheet object's
  +0x48 is a plain record count read by FUN_14007fb0 - the hit belongs to a
  different class and proves nothing about the sheet object.
- Window analysis: with the ctx value above 15 every 4-bit nibble comparison
  accepts, so the window cannot be what rejects 76/297 at levels 15/18/19
  [INFERENCE]; another condition must be responsible.
- No writer of sheet +0x2c/+0x30 is bound; next route: locate the class vtable by
  a dword run of getter addresses, then its constructor.
- No load, no port change.
- evidence/rl5-c621-operand-census-not-anchored-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2818, "iteration_id": "Iteration2818", "cycle_id": "RE-C621", "started_utc": "2026-12-21T06:20:30.385723+00:00"} -->

<!-- re-report {"iteration": 2818, "iteration_id": "Iteration2818", "cycle_id": "RE-C621", "outcome": "completed", "body_sha256": "fe2e4caab6e3373a8ffb4885a5185bc56bc0af1c471fb572338d1926488d5f82"} -->
## Iteration2818 (RE-C621 r2/G3): the vtable route is negative

- The nineteen getters calling FUN_14007fb0 occur zero times as dwords in
  Server.dll, Client.dll and GoldenLand.exe; the positive control 0x1408dc68
  fires in Server.dll, so the scan works.
- No static vtable stores them; combined with the non-anchored 0x2c/0x30 census,
  neither the appender nor the operand writers are identified.
- Anchored census negative so far in its executed scope; no classified path
  reproduces the retained readouts. The r2 review is due after this start.
- No load, no port change.
- evidence/rl5-c621-vtable-route-negative-20261221.json.
<!-- /re-report -->
