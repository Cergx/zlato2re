# Iteration982 — Client cell-marker consumer trace

## Question and result

Does the native Client `cell_noway_small` / `cell_noview_small` handle reach the actual map-cell consumer, and does that consumer establish L1_3 walkability or coordinates?

**Result: research-only.** In the already open read-only Ghidra `Client.dll` program (image base `0x12000000`), the widget load/init and input/render path were inspected. They establish a generic cell-map/debug UI and a pointer hit-test path; they do not establish use of the marker handles as movement collision or a join to L1_3 terrain.

## Captured static facts

- `FUN_1202d1ec` loads debug textures including `_debug.cell_noway_small` to `this+0x955c`, `_debug.cell_noview_small` to `this+0x9560`, and `_debug.cell_focus` to `this+0x9528`. The initializer `FUN_1202e548` receives viewport bounds, calls the loader and creates the surface; callers `FUN_120ca75c` and `FUN_120c9cc0` supply map dimensions.
- A bounded executable-instruction search for immediate offset `0x9528` scanned 282,970 instructions, found five matches, and was not truncated. Besides loader/destructor/reset references, one read is at `0x1202c868`: it draws the focus texture from `this+0x9528` at cell-descriptor coordinates. This is a positive consumer for the loader/renderer, not evidence that `+0x955c/+0x9560` implement passability. Existing direct field scans for those latter two slots remain at Iteration976 paths; they showed constructor/destructor/reset refs only. Computed aliases are not ruled out.
- The per-frame input path through `FUN_120c86b8` converts pointer pixels with `FUN_1202eaf4` (subtract widget origin, add scroll offsets), computes clamped cell indices in `FUN_1202eb44` by dividing by 12 and 9, and hit-tests child records through `FUN_1202e308` (`this+0x95d0`, child vtable `+0x10`). This is UI hit testing; no walkability predicate was found in the inspected path.
- The paired widget draw path `FUN_120c8e68` reaches `FUN_1202effc`; `FUN_1202f17c` draws a four-layer grid using cell records at `this+0x8344` and 24x18 UI-pixel tile rectangles. It resolves per-cell resource IDs and blits images. The inspected routines establish rendering data and UI coordinates only, not a movement-side mask consumer.
- L1_3's 4176x3132 layer image over 174x174 cells has the same 24x18 pixel quotient. This equality is not a join between the Client widget's four-layer records, L1_3's `.lvl`/SEF data, and terrain policy. No link to a passable/blocked/unknown terrain value, actor start, or movement command was observed.

## Limits and disposition

These are bounded Ghidra static observations, not runtime observations. Direct references and inspected call paths did not show a downstream read of `+0x955c/+0x9560`; this is not proof that computed/indirect uses do not exist elsewhere. The map widget may render/select cells but has not been shown to gate movement. `Scene.solid()` remains intentionally unsupported. No PORT_ONLY mover/profile, luminance-derived terrain, guessed MHDR predicate, or RL_5 state was added. No code or tool changes, game launch, debugger, instrumentation, or Ghidra project writes occurred in this iteration.

## Next bounded route

Within C020's final remaining start, inspect the producer of the Client widget's per-cell records at `this+0x8344`, using the already proven draw path as the positive control. Test whether its source is explicitly the L1_3 level resource and whether any actual movement-side consumer shares that source. Do not repeat the marker-string xrefs, direct `+0x955c/+0x9560` scans, viewport helper disassembly, Server grid census, or luminosity analysis. If the producer is only generic display data or cannot join to a movement gate and exact terrain domain, stop integration and request the mandatory C020 review at the N boundary.

## Evidence/reuse

- Product summary: `evidence/product-iteration-982.json`.
- Prior exact loader/direct-field evidence: `evidence/product-iteration-976.json`; `runs/iteration976_l13_3_debugcell-xref/terrain-source-probe.md`; `runs/iteration976_l13_3_debugcell-xref/ghidra-responses.txt`.
- Iteration981 statement of existing L1_3 gap and prior host path: `runs/iteration981-mask-caller-byte-reader.md`, `runs/iteration980-host-mask-consumer-summary.md`.
- L1_3 implementation boundary: `replay/scene_render.py:195-212,607-703`.
- Active scope/acceptance: `AUTONOMOUS_RE_TASK_PLAN.md`.

The Ghidra MCP responses were selectively summarized here; no full response log was captured to disk, so this note is the durable record of the exact relevant result rather than a claim that a raw transcript exists.
