# Iteration981 — RE-C020 candidate-call data source

## Question and result

The `FUN_00415E88` candidate is not established as an actor-coordinate or L1_3 terrain producer. In the already decoded branch before the indirect call at `0x00415F70`, the receiver (`ESI`) is used by bounded binary-reader helpers: `FUN_00412E6C` consumes an unsigned byte and advances `[ESI+0x200C]` by one, `FUN_00412EF8` consumes a little-endian dword and advances it by four, and `FUN_00412E90` consumes a signed little-endian word and advances it by two. All check the next cursor against `[ESI+0x2008]` and return `-1` on insufficient input. The callsite reads one byte, two dwords, and two words before dispatching through `global[0x0046D830]`'s loaded vptr at slot `+0x64`; a sibling branch dispatches slot `+0x68`.

This grounds the immediate input as a byte-record/stream reader, not proof of the field semantics or any map relationship. The `+0x64/+0x68` callback target, vtable identity, field-to-coordinate meaning, and record producer remain unresolved. The bounded `0x0046D830` xref set lists one reset write and numerous reads; it does not establish a nonzero producer or vptr identity. The known `0x00484A00` constructor target stored at `0x00469D64` remains distinct and is not proven to feed this global.

## L1_3 integration check

The existing actual L1_3 viewer decodes exact `BLK_MPSZ` and `BLK_MHDR` geometry and resource placements; `scene_render.Scene.solid()` deliberately raises because neither `all-absent` nor `any-absent` MHDR predicate maps to the room floor. A `layer.jpg`-derived luminosity/void mask is a rendering/void aid, not terrain. The separately named Client `cell_noway_small`/`cell_noview_small` assets remain loader-only evidence from Iteration976, with no established join to L1_3 passability. No valid terrain policy or PORT_ONLY mover start/profile can be admitted from these facts. Do not introduce a luminance mask, guessed walkability, or manual/default anchor.

## Disposition

Research-only. No code/gameplay change. No game runtime, native input, debugger or new Ghidra session was started. Reuse Iteration980's preserved positive-controlled `host_action_full` query logs and `evidence/native-lvl-block-reader-401000.json`; do not repeat the host slot or Server grid census. A useful next in-plan attempt is a call-chain/dataflow trace from the already known Client `cell_noway_small` loaded handle into the actual map-cell consumer, with a positive control on the loader and a callsite/control-flow validation. If that does not connect to L1_3 and a verified terrain domain, stop speculative terrain integration rather than turning debug art or background luminance into blockers.

## Evidence

- `evidence/product-iteration-981.json`
- Iteration980 callsite/helper/global detail: `runs/iteration980-context-00415f70-v2/query-script.log`, `runs/iteration980-helper-00412e6c/query-script.log`, `runs/iteration980-helper-00412ef8/query-script.log`, `runs/iteration980-helper-00412e90/query-script.log`, `runs/iteration980-global-0046d830/query-script.log`, and `runs/iteration980-mask-consumer-caller-00418131/query-script.log`
- Existing L1_3 image/domain and unsupported MHDR walkability contract: `replay/scene_render.py:195-212,607-703`
- Existing terrain scope and acceptance: `AUTONOMOUS_RE_TASK_PLAN.md`
