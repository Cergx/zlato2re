<!-- re-reports {"cycle_id":"RE-C020","revision":2,"review_baseline":975,"N":8} -->

# Active autonomous RE iteration reports

RE-C020 revision2, G2, baseline/review baseline975, total N=8 maximum unique starts
including failures/interruption; 4/8 consumed (976–979 all research-only).
Mandatory r1 review at4/4: `reviews/review-RE-C020-r1.md`; same outcome remains
open, no cycle close/report reset/reporter. Pending review remains authoritative
until default verifies the ready revision receipt and resolves it.
Target remains terrain-checked movement integrated into the actual calculated
L1_3 owner/dialogue/journal session. R2 follows the distinct host terrain/mask
producer and supported port viewport/admission path, not another Server-grid
census. Actual inputs and consumer verification are mandatory; fixtures/camera
pan are partial. Explicit admitted terrain-only PORT_ONLY does not imply native
click, terrain/occupancy parity or naturally controlled-actor identity.

C019 revision1 genuinely closed completed975–975,1/4 for its resource-backed
read-only two-name outcome. Its exact final plan and all active reports, including
the canonical975 start/completed report and planning-time preambles, were archived
and byte-verified before this reset:
`reviews/archive/RE-C019/task-plan-r1.md`, `iteration-reports.md`, `closure.json`.
The replaced global summary is retained as `global-plan-final-r1.md`.
Review: `reviews/review-RE-C019.md`; verified pre-reset recovery:
`reviews/transitions/RE-C019.pre-reset.json`. Name association remains
STRONG_INFERENCE and UI PORT_ONLY; native name lookup/use and item actions unknown.

Historical C019→C020 activation: `reviews/transitions/RE-C019.json`; C019 result
is already acknowledged. Do not activate that receipt again for this revision.
R1 plan, this file's full pre-revision bytes and replaced global summary were
archived/byte-verified before metadata edits under `reviews/archive/RE-C020/`;
`revision1-closure.json` records superseded revision, not a closed cycle.
Recovery: `reviews/transitions/RE-C020-r1-to-r2.pre-revision.json`.
Ready revision receipt: `reviews/transitions/RE-C020-r2-review.json`.

All four canonical starts and final reports below are retained verbatim.
Unique starts976–979 count4; all four outcomes are research-only; no unfinished,
failed or interrupted starts. No future start is recorded. First eligible new
start980 requires verified review resolution and a later permitted invocation.
Only default appends canonical accounting; only strategist archives/changes this
metadata. No closed-cycle activation, reporter or accounting reset for r2.

<!-- re-start {"iteration": 976, "iteration_id": "Iteration976", "cycle_id": "RE-C020", "started_utc": "2026-10-17T04:25:28.734758+00:00"} -->

<!-- re-report {"iteration": 976, "iteration_id": "Iteration976", "cycle_id": "RE-C020", "outcome": "research-only", "body_sha256": "5bf358c551d1f329415a49fed37958ae27ab69d7fff4710d3505f18332ae5b2f"} -->
Iteration976 / C020. Intended: resolve the L1_3 movement terrain source/domain and coordinate contract needed for a terrain-checked mover in the actual Kotar consumer. Result: research-only; acceptance unmet; no new gameplay behavior or code. Client.dll static query: `cell_noway_small` and `cell_noview_small` xref only to the loader that stores resource handles at object+0x955c/+0x9560. The bounded direct-field instruction query (282,970 parsed instructions; constructor positive control) returned only constructor, cleanup and reset sites; map-dimension diagnostics belong to a debug/person-list function. L1_3's four MHDR value slots have 199–215 distinct values each; their correlation with layer.jpg brightness does not establish walkability. Exact blocker: native L1_3 terrain producer and movement-coordinate transform remain unknown. Do not reuse image luminance, MHDR absent/index predicates, RL_5 samples or debug asset names as collision semantics. Verification and hashes: `runs/iteration976_l13_3_debugcell-xref/terrain-source-probe.md`, `ghidra-responses.txt`; no runtime launched. Next: trace an actual movement/collision consumer to its terrain source and map-space transform, then connect only supported behavior to `replay.input_play`. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 977, "iteration_id": "Iteration977", "cycle_id": "RE-C020", "started_utc": "2026-10-17T04:39:40.653217+00:00"} -->

<!-- re-report {"iteration": 977, "iteration_id": "Iteration977", "cycle_id": "RE-C020", "outcome": "research-only", "body_sha256": "710df69a7283ad2206ab44e56af9a5786d6cdd15afbd6bf8695abc51b4a85e16"} -->
# Iteration977 — RE-C020 static terrain-source probe

**Goal:** connect the native L1_3 movement gate to scene terrain and coordinate mapping before integrating the Kotar mover.

**Result:** Server.dll `FUN_1401ff50` queues movement only after `FUN_14015b48` returns 0. The gate checks bounds against object fields +0x50/+0x54 and tests `DAT_14088dac` at target/footprint coordinates. `FUN_14012b18` allocates a width×height dword grid initialized to `-1`; two callers source dimensions through vtable +0x48 and load level `.sef` data. `FUN_140319a0` parses named SEF `cell_groups` into its owner object at +0x1ce4. No dataflow from those groups to the movement grid, populated-value meaning, terrain source, or click-to-grid transform was established. This does not prove the grid is terrain or actor occupancy.

The exact L1_3 SEF member hashes to `abdbee6b08f369902bc77a612f8cb49d965a8dd0d101b9fc64fbedbe564e4aa9`; the existing parser returned 14 groups/26 coordinates without overflow or unknown tokens. LVL `BLK_CGRP` remains unjoined.

**Executable gameplay added:** none. Only the bounded Ghidra direct-global-reference query was added; its read-only runner smoke passed. No game launch. All nine Ghidra manifests report successful verification and cleanup.

**Evidence:** `evidence/product-iteration-977.json`; logs/manifests under `runs/iteration977-*`.

**Next:** trace a concrete grid-cell writer and the L1_3 click-to-grid mapping; test whether SEF `cell_groups` or LVL `BLK_CGRP` reaches the gate before integrating terrain. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 978, "iteration_id": "Iteration978", "cycle_id": "RE-C020", "started_utc": "2026-10-17T05:02:49.923712+00:00"} -->

<!-- re-report {"iteration": 978, "iteration_id": "Iteration978", "cycle_id": "RE-C020", "outcome": "research-only", "body_sha256": "2a7339135b3a824d9f9d6db67a9dd2d8ba78c3b64c289f5a76b3e0e9d6364cf8"} -->
**Iteration978 — RE-C020 rev1 (G2).** Intended outcome: trace a concrete writer/caller for the movement grid and test whether it establishes terrain or L1_3 input mapping. **Result:** research-only. Read-only Server.dll decompiles recovered `FUN_14012cdc` cell assignment and `FUN_14020c64`/`FUN_14020cc4` footprint writers. Movement path `FUN_1401ff50` invokes the gate and refreshes the grid on rejection; other movement helpers update positions and footprints. Writer stores object `+4`; no evidence equates it with gate exception `+0x20` or proves terrain/occupancy meaning. L1_3 24x18 image pixels/MHDR cell versus generic 12x9 movement step is arithmetic only, not a native click transform. The port still instantiates `GroundMovement` only for RL_5; no executable behavior added. **Verification/evidence:** 14 read-only Ghidra runs passed, query verifier/control positive, disposable content unchanged and cleanup verified; no native game started. Detail: `evidence/product-iteration-978.json`, `runs/iteration978-grid-population.md`, `runs/iteration978-*/`. **Next:** determine grid dimensions/source and L1_3 coordinate ingress, without assuming terrain semantics. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 979, "iteration_id": "Iteration979", "cycle_id": "RE-C020", "started_utc": "2026-10-17T05:14:51.019954+00:00"} -->

<!-- re-report {"iteration": 979, "iteration_id": "Iteration979", "cycle_id": "RE-C020", "outcome": "research-only", "body_sha256": "c7ac760ae31f8a1e0e397551e67a1d89bff63d11ee64485c4ed8316fb126435b"} -->
**Iteration979 — RE-C020 rev1 (G2).** Intended: determine the movement-grid dimensions/provider and whether its population supports L1_3 terrain movement. **Result:** research-only; no gameplay/code added. Static evidence: Server `GetServerAPI` copies host API `+0xA4` to `DAT_14088e30`; the host vtable `+0x48` callback returns object `+0x328/+0x32c`, previously established as doubled `BLK_MHDR` dimensions. `DAT_14088dac` is allocated from this pair and initialized empty; a bounded 53-reference census found only the constructor store/reset as pointer writes. The direct cell setter has exactly two callers, both actor-footprint refresh helpers supplying object `+4`. This does not prove cell semantics or link `+4` to the movement gate's `+0x20` exception. No L1_3 click/viewport mapping or Mhdr passability policy is supported, so Tk integration would invent inputs. Five disposable Ghidra queries passed positive-control/content/cleanup checks; no native process or instrumentation. Evidence: `evidence/product-iteration-979.json`, `runs/iteration979-grid-provider-contract.md`, five `runs/iteration979-*` directories. Next: reviewer to choose the smallest route that establishes L1_3 target/domain and admitted mover input. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 980, "iteration_id": "Iteration980", "cycle_id": "RE-C020", "started_utc": "2026-10-17T05:32:20.433131+00:00"} -->

<!-- re-report {"iteration": 980, "iteration_id": "Iteration980", "cycle_id": "RE-C020", "outcome": "research-only", "body_sha256": "5dd8038795da1480be374804009e33c5c2ab5cdd367b5593003e1862cb3d5841"} -->
**Iteration980 — RE-C020 revision2, G2.** Intended: trace host-owned mask-slot consumers and their argument/state producer toward L1_3 terrain. **Result:** research-only; acceptance unmet; no port gameplay behavior. The positive-controlled `host_action_full` census covered 75,024 decoded executable instructions and found exactly two `CALL [reg+0x64]` sites. One is in `FUN_0040EAC8`; the other, in `FUN_00415E88`, is reached from an actor-state caller and has an adjacent `+0x68` dispatch. Their global-held vptrs are not proven to be vtable `0x00484A00`; accessor arguments, bit meaning, data producer and L1_3 terrain/image mapping remain unknown. The retained `+0x330` MHDR packed-mask arithmetic is not by itself a passability policy, so no mover was integrated. Final verification: 28/29 read-only Ghidra manifests passed; the one failure was the initial control-address mismatch. All 29 verify cleanup and unchanged disposable content; final v4 scanner run passed. Details: `runs/iteration980-host-mask-consumer-summary.md`, `evidence/product-iteration-980.json`, `runs/iteration980-*`. Native gameplay not launched. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 981, "iteration_id": "Iteration981", "cycle_id": "RE-C020", "started_utc": "2026-10-17T05:53:13.767706+00:00"} -->

<!-- re-report {"iteration": 981, "iteration_id": "Iteration981", "cycle_id": "RE-C020", "outcome": "research-only", "body_sha256": "ca41054ab65a696313e6805de9003675bf5ba208947deae5edd6f0f0e1ac36cd"} -->
**Iteration981 — RE-C020 revision2, G2.** Intended: trace the existing `FUN_00415E88` actor-state/global producer and determine whether its +0x64 dispatch connects to the known host class or L1_3 terrain; pivot to established L1_3 resources if unsupported. **Result:** research-only; acceptance unmet; no gameplay/code added. Reused static listings show that the candidate branch reads one byte, two dwords and two signed words via bounded `[ESI+0x2008/+0x200C]` reader helpers before the indirect call. This does not establish field, dispatch or map semantics; global `0x46D830` remains unlinked to vtable `0x484A00`. Existing L1_3 code proves resource geometry but no walkability rule; its image-derived void mask is not terrain. Iter976’s `cell_noway_small` handle remains unjoined to a movement consumer. **Next:** trace the actual downstream Client handle consumer, reusing its existing exact loader evidence. Evidence: `evidence/product-iteration-981.json`, `runs/iteration981-mask-caller-byte-reader.md`, cited Iter980/976 logs and `replay/scene_render.py`. No game/runtime/debugger/new Ghidra process; verification uses evidence read-back and repository validator. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 982, "iteration_id": "Iteration982", "cycle_id": "RE-C020", "started_utc": "2026-10-17T06:01:52.402869+00:00"} -->

<!-- re-report {"iteration": 982, "iteration_id": "Iteration982", "cycle_id": "RE-C020", "outcome": "research-only", "body_sha256": "b154696835f2007da0ea0190bc32ad07c921e65e5d83c66424f0ee6cb6294768"} -->
**Iteration982 — RE-C020 revision2, G2.** Intended: trace the Client `cell_noway_small` handle into its actual map-cell consumer and test an L1_3 terrain join. Result: research-only; no gameplay or code added. Read-only Ghidra Client.dll inspection found the focus texture drawn from `this+0x9528`; the input path converts pointer coordinates to clamped 12x9-pixel UI cells and hit-tests child widgets. A separate renderer draws four resource layers from per-cell records using 24x18-pixel rectangles. These are UI/rendering contracts, not a movement passability rule. The matching 24x18 L1_3 image-cell quotient is arithmetic only; no resource, terrain, gate, or actor-start join was established. Do not treat bounded direct-reference absence as proof of no alias. No game/runtime/debugger or Ghidra process was launched; no Ghidra writes or code edits. Evidence: `evidence/product-iteration-982.json`, `runs/iteration982-client-mask-consumer.md`; prior loader/context evidence is linked there. C020 movement acceptance remains unmet. Next: bounded trace of the actual `this+0x8344` cell-record producer, verify explicit L1_3 and movement-gate joins; otherwise close partial at the cycle budget. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 983, "iteration_id": "Iteration983", "cycle_id": "RE-C020", "started_utc": "2026-10-17T06:16:40.210049+00:00"} -->

<!-- re-report {"iteration": 983, "iteration_id": "Iteration983", "cycle_id": "RE-C020", "outcome": "research-only", "body_sha256": "1713c0800dd705110b6e5f562af0887c0c1bc237da7e3557a43e988414de10ca"} -->
Iteration983 (RE-C020): traced Client `this+0x8344` table setup to dynamic API slot `DAT_12110f3c+0x5c`; the inspected consumers perform cell-mask/selection processing and clipped map-widget rendering, not a demonstrated mover gate. Generic `levels_pack\\%s` bitmap paths do not identify L1_3, and provider bytes/source plus any shared movement consumer remain unknown. No port behavior or code changed. Read-only Ghidra on the existing Client program; 0x8344 scan positive control found 12/12 direct matches in 282,970 instructions, not truncated; the final candidate consumer was decompiled. Evidence: `runs/iteration983-cell-table-producer.md`, `evidence/product-iteration-983.json`. C020's 8/8 limit is reached with acceptance unmet; mandatory slow review before further RE. Measured time/usage: unavailable.
<!-- /re-report -->
