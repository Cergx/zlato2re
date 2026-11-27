<!-- re-reports {"cycle_id":"RE-C362","revision":8,"review_baseline":2261,"N":3} -->

# Active autonomous RE iteration reports

RE-C362 r8/G4/N3 — Whole call-graph closure, same-start install, real consumer.
Cycle baseline 2254; review baseline 2261; interval 0/3, cycle 7/10. First 2262, review by 2264/before 2265. Starts/reports 2255–2261 preserved verbatim.
Closed C361 reports: `reviews/archive/RE-C361/iteration-reports.md`.

<!-- re-start {"iteration": 2255, "iteration_id": "Iteration2255", "cycle_id": "RE-C362", "started_utc": "2026-11-27T05:37:31.482630+00:00"} -->

<!-- re-report {"iteration": 2255, "iteration_id": "Iteration2255", "cycle_id": "RE-C362", "outcome": "partial", "body_sha256": "4d92661f97ea74a60b6134c55078f039b2c120d984b99f15590e6fff938aa8b5"} -->
C362 r1 research-only/partial (PORT_ONLY). Reused the retained native RE trail: evidence iterations 1706/1709/1712/1714/1715 and the hash-pinned raw disassembly `runs/iteration1714-c158-receiver/raw-disassembly.txt` (`2137a2de…`). RS_QuestEnable id 0x07000002 maps to handler 0x14040448; the retained disassembly shows the guard, globals 0x14089748/0x14089740 passed to manager 0x14059F6C, vtable string resolution and a 0x58-byte record insertion. Exact record fields, persistent writer and downstream reader remain unbound.

Packaged catalog control: `L10_money` resolves to quest key 220 with localized title `Долги`; `L10_money_1` resolves to key 221 with the Grimhild debt description. `hvarung` is absent from the quest catalog, all 45 sdb tables and the catalog; the control pair `starosta`/`som` confirms the second RS_QuestEnable argument is not a quest reference key. Its semantic role cannot be inferred from names.

The active plan explicitly forbids substituting name-based behavior. Therefore no quest registration, journal row, checkpoint extension or product change was made. A temporary defensive panel change was reverted to the exact C361-final product code. Early review is requested because the debt semantics are materially unbound; the next step must either bind the second argument/writer/reader from source or record a scope decision.
<!-- /re-report -->

<!-- re-start {"iteration": 2256, "iteration_id": "Iteration2256", "cycle_id": "RE-C362", "started_utc": "2026-11-27T06:09:53.929252+00:00"} -->

<!-- re-report {"iteration": 2256, "iteration_id": "Iteration2256", "cycle_id": "RE-C362", "outcome": "partial", "body_sha256": "e9f039f48b913aa76a5e832a20d74e187564a691033b836741382384280e67b5"} -->
C362 r2 research-only/partial (PORT_ONLY). Statically bound both resolver providers of RS_QuestEnable from the authoritative GoldenLand.exe (SHA `7854019e...`). The API table base 0x46C200 receives single_quest_tech provider at +0x40 (global 0x46C344) and cities_tech provider at +0x4C (global 0x46C338). `hvarung` is the first row of `sdb\diary\cities_tech.sdb` (SHA `481f638d...`) with numeric key 0 after XOR 0xAA decoding; positive control `som` is key 10 in the same table and is used as the second argument in authored l89 `RS_QuestEnable('starosta','som')`. `walk_sdb_auto` misclassified this payload as plaintext; the absence of the SDB magic and the host loader at 0x408A00 prove XOR 0xAA.

Lookup contract: vtable 0x47F808 slot +0x2C = 0x408E84; hash lookup 0x4031C4 compares strings and returns the node; insertion 0x408808/0x4088BE stores the SDB key at node+4. A miss leaves the out-parameter untouched; a hit with key 0 writes 0 and returns success. Thus the second argument is a city technical name, not a quest key and not a missing value.

Server-side record fields, StageEnable absent-root allocation and stack-derived visibility/selector/date words remain unproven. Per the active plan, no quest installation, journal row, schema extension or product change was made. Early review requested for the next bounded source route.
<!-- /re-report -->

<!-- re-start {"iteration": 2257, "iteration_id": "Iteration2257", "cycle_id": "RE-C362", "started_utc": "2026-11-27T06:24:13.344315+00:00"} -->

<!-- re-report {"iteration": 2257, "iteration_id": "Iteration2257", "cycle_id": "RE-C362", "outcome": "partial", "body_sha256": "1c4c2ace3444257b09e114d6669d3b4f9a49852a54338f4eb8e9abc43d235f3d"} -->
C362 r3 research-only/partial (PORT_ONLY). Closed part of the native record layout from two retained sources: the observed road/road_1 pending records of iteration924 and the raw 0x14059F6C manager disassembly of iteration1714. The 0x58-byte record has quest key at +0x00, child key at +0x04 (-1 for a root writer), value word 0 at +0x08, root/stage flag 1/-1 at +0x0C, and the second resolver result (city key) at +0x54. The manager sets a presence bitmap at +0x0C and copies the record into its +0x04 array.

The observed stage pending record contains non-zero tail dwords 17/18 that are not derived from the two command strings; the prior synthetic-stack emulation used zeros there and is diagnostic only. Missing-root allocation/map in 0x14059030 and the stack-derived visibility/selector/date words remain unbound.

Per the r3 gate, no quest registration, journal row, schema24 v2, graphical install or product change was made. Early review is requested for the next bounded source/runtime route.
<!-- /re-report -->

<!-- re-start {"iteration": 2258, "iteration_id": "Iteration2258", "cycle_id": "RE-C362", "started_utc": "2026-11-27T06:30:28.211909+00:00"} -->

<!-- re-report {"iteration": 2258, "iteration_id": "Iteration2258", "cycle_id": "RE-C362", "outcome": "partial", "body_sha256": "185361a7678a2fa1b10f4cc2d1afea2e077bad9027ca7080141e2ac00e104ae5"} -->
# RE-C362 r4 — research-only partial

Decoded the Journal tab-1 consumer chain in authoritative Client.dll
(`fbf213b4…`). `FUN_1207f5cc` requires record `+0x0C == 0` and consumes
`+0x54` as the city tail word; `FUN_120806bc` consumes `+0x10` as the
tab-1 bitmap index. A new-key insertion path admits a root with those
fields. The ordered P551 batch instead delivers root first and child
second through the existing-key append path at `0x1208083d`, whose
membership and localized text selection remain undecoded. Native root
and child `+0x10` allocation is unbound, so no synthetic selector may be
installed or persisted.

A temporary diagnostic projection was built to test the route and then
fully reverted. `replay/quest_registration.py` and `replay/placed_terminal.py`
match pre-r4 HEAD exactly; focused quest tests pass (15 OK). No quest
registration, Journey Journal row, schema24 v2, native parity or
graphical acceptance is claimed. Evidence: `evidence/product-iteration-2258.json`,
validator failures 0. Request an early strategist decision on the
bounded selector route or an honest partial/blocked closure.
<!-- /re-report -->

<!-- re-start {"iteration": 2259, "iteration_id": "Iteration2259", "cycle_id": "RE-C362", "started_utc": "2026-11-27T06:52:47.563223+00:00"} -->

<!-- re-report {"iteration": 2259, "iteration_id": "Iteration2259", "cycle_id": "RE-C362", "outcome": "partial", "body_sha256": "a365a06cf77e4713d48d6971c940837a65a830f0af8ae0eef28f92b5c870a39c"} -->
# RE-C362 r5 — research-only partial, stop before install

The Server `RS_QuestEnable` manager at `0x14059f6c` initializes the
0x58-byte record fields `+0x00` (quest key), `+0x04` (child sentinel),
`+0x08` (value 0), `+0x0C` (flag 0) and `+0x54` (city key). It never
writes `+0x10` (stack `+0x80`); the manager copies that uninitialized
stack word into the slot at `0x1405a0c4`/`0x1405a0c7` and `0x1405a18d`.
Client `FUN_120806bc` consumes `+0x10` as the tab-1 bitmap index, so no
source-supported debt selector can be projected.

No slot ordinal, observed storyline selector255, or synthetic zero can
substitute for this uninitialized field. No quest registration, Journey
Journal row, schema24 v2, native parity or graphical acceptance was
attempted. Evidence: `evidence/product-iteration-2259.json`, validator
failures 0. Request an early strategist decision on the bounded route
or honest partial/blocked closure.
<!-- /re-report -->

<!-- re-start {"iteration": 2260, "iteration_id": "Iteration2260", "cycle_id": "RE-C362", "started_utc": "2026-11-27T07:04:04.510402+00:00"} -->

<!-- re-report {"iteration": 2260, "iteration_id": "Iteration2260", "cycle_id": "RE-C362", "outcome": "partial", "body_sha256": "3d05b6293eb8a546a51a44399f1d9646c3ab4110cc57af55ce88c0546113edf2"} -->
# RE-C362 r6 — research-only partial

The root selector join is closed: the Server fill consumer writes
`0xff-count` for a new root and `0x1ff-count` for an existing-root
completion into the exported `+0x10`.

In this iteration the Client ordered root-then-child append path was
decoded at `0x1208083d`–`0x12080979`: a subordinate 0x58-byte record is
allocated, its fields are copied, and the root child count is
incremented. Unlike new-key root insertion, this path does not set the
tab-1 bitmap bit or store a key at a bitmap index. Child localized-text
consumption and P551's manager `+0x8C` branch remain unbound.

No quest registration, Journey Journal row, schema24 v2, native parity
or graphical acceptance was attempted. Evidence:
`evidence/product-iteration-2260.json`, validator failures 0. Request an
early strategist decision on the remaining joins or honest closure.
<!-- /re-report -->

<!-- re-start {"iteration": 2261, "iteration_id": "Iteration2261", "cycle_id": "RE-C362", "started_utc": "2026-11-27T07:13:16.507675+00:00"} -->

<!-- re-report {"iteration": 2261, "iteration_id": "Iteration2261", "cycle_id": "RE-C362", "outcome": "partial", "body_sha256": "59754f725a9fd64bff55ba7568b129f48fb951de66b83cb075ceaf0f24588e31"} -->
# RE-C362 r7 — research-only partial

Decoded the previously omitted Client existing-key child append range
`0x12080866-0x120808d5`: guards and notifications, with no direct
diary-bitmap write in the decoded range. Calls to `0x120c4dfc` and
`0x1209b840` have side effects not bounded here, so child membership and
localized-text consumption remain UNBOUND. P551's manager `+0x8C`
branch also remains unbound.

No quest registration, Journal row, schema24 v2, native parity or
graphical acceptance was attempted. Evidence:
`evidence/product-iteration-2261.json`, validator failures 0. Request a
strategist decision on the remaining joins or honest closure.
<!-- /re-report -->

<!-- re-start {"iteration": 2262, "iteration_id": "Iteration2262", "cycle_id": "RE-C362", "started_utc": "2026-11-27T07:23:29.453760+00:00"} -->

<!-- re-report {"iteration": 2262, "iteration_id": "Iteration2262", "cycle_id": "RE-C362", "outcome": "partial", "body_sha256": "055086cd4b6ba82d5eeb4f8d9a5d7a25cc29b850db79765bad1f2a57d365e701"} -->
# RE-C362 r8 — research-only partial, stop before install

The bounded call-graph batch did not authorize installation. Closed joins:
root selector allocation (0xff-count/0x1ff-count), ordered subordinate
record copy and child-count increment, no direct diary-bitmap write in the
decoded append range with bounded callees, and manager +0x8C branch
semantics (`gv_is_multiplayer`: 0 single-player city/tab1, nonzero
multiplayer storyline/tab0). The ordinary C361 single-player route is the
zero-branch control.

Only child localized-row text selection remains UNBOUND; actual native P551
invocation was not observed. Per r8 plan, stop before install and request a
strategist decision; recommend honest partial closure with a successor at
8/10 starts. No quest registration, schema24 v2, native execution or
graphical acceptance was attempted. Evidence: `evidence/product-iteration-2262.json`,
validator failures 0.
<!-- /re-report -->
