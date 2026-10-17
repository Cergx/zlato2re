# Iteration983 — Client cell-table producer trace

## Question and result

Can the Client cell records at `this+0x8344` be joined to the exact L1_3 resources and to a movement/passability consumer?

**Result: research-only; no integration support.** Read-only Ghidra inspection of the existing `Client.dll` program identifies a dynamically supplied table provider and several cell-widget consumers. The inspected consumer path performs cell selection, mask-oriented UI processing and image-buffer rendering; it does not establish a movement gate. The provider's implementation/data source and an exact L1_3 terrain join remain unresolved.

## Bounded observations

- Immediate operand `0x8344` search was run across the already-open `Client.dll` (base `0x12000000`) with the known renderer as a positive control. `FUN_1202f17c` produced the expected two reads at `0x1202f1e0` and `0x1202f2ec`; the complete executable scan reported 282,970 instructions, 12 matches, not truncated.
- Of those 12 direct references, `FUN_1202e370` contains the sole direct write: at `0x1202e387` it stores the returned pointer into `this+0x8344`. The return comes from a function pointer at `DAT_12110f3c+0x5c`; adjacent `+0x44` API calls provide two bounds stored at `+0x95a0/+0x95a4`. `FUN_1202b608` is the direct caller of this setup routine.
- `FUN_1202b608` is a map-change/resource path: it reads current map name/metadata through the dynamic API, resolves the active map object, calls its slot `+0x64`, prepares level bitmap resources, then installs the cell-table pointer. `FUN_1202a9d4` prepares generic `levels_pack\\%s\\bitmaps\\masks`, `masks_alt`, animated and static image assets. These format strings do not name L1_3; the `+0x5c` provider target and returned table bytes were not identified.
- Decompilation of the remaining principal reader `FUN_1202c8ac` shows that it tests per-cell layer flags, invokes cell-mask/selection work, prepares clipped image buffers and calls cell drawing routines (`FUN_1202c6f0`, `FUN_1202c868`, or `FUN_1202c424`); the function then draws visible records through `FUN_1202f17c`. `FUN_1202bc54` is explicitly a UI `ApplyCellMask` operation and scans adjacent records by flag/value. This inspected path is a map-widget/rendering consumer, not an observed actor movement/passability predicate.
- No exact C020 L1_3 resource join, terrain-coordinate/domain rule, or shared movement-side consumer was demonstrated. Do not reinterpret these display flags as walkability. Equal UI/image tile dimensions are not a join.

## Disposition and boundaries

No code or gameplay changed. `Scene.solid()` and L1_3 movement remain unsupported; do not add a guessed terrain policy, PORT_ONLY mover admission, RL_5 transfer, image/luminance mask, or synthetic movement profile. The blocker is specific: the Client API provider implementation behind `DAT_12110f3c+0x5c`, its map-specific source/data, and any actual movement consumer sharing those bytes remain unknown. The existing C020 mover acceptance is unmet; this is the eighth and final start, so request the mandatory strategic review before any new RE iteration.

## Verification and provenance

- Ghidra actions were read-only against the already-open program; no new Ghidra process/project write, native game, debugger, instrumentation or runtime was started.
- Exact addresses and bounded query counts above are transcribed from the MCP results. Full raw MCP output was not archived; this note is the durable bounded result, not a claim of a raw-log file.
- Prior inputs reused: `runs/iteration982-client-mask-consumer.md`, `evidence/product-iteration-982.json`, `evidence/product-iteration-976.json`, and the C020 r2 plan.
