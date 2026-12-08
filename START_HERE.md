# Start here

For a specific operator request, start with the request and the [current RE board](docs/RE_TASKS.md) if it affects the work. The workflow below describes the whole-game bootstrap. For short game actions, use the `zlato2re-game-command` OMP skill.

When the user says `начинай работу`, reverse-engineer the whole game in bounded, evidence-backed slices. Do not make the door renderer the first or mandatory target.

## 1. Read the bounded context

Read, in order:

1. `FULL_GAME_SCOPE.md`
2. `START_FULL_GAME.md`
3. `RESEARCH_BRIEF.md`
4. `EVIDENCE_CONTRACT.md`
5. `TRACE_SCHEMA.md`
6. `probe/README.md`
7. `replay/README.md`

The runtime and resource manifests describe project artifacts. Machine-local inputs are resolved from ignored `local/host.json` through `automation.host_paths`; runtime experiments use `runtime/disposable/work`.

Do not load the full disassembly into the prompt. Read only manifest ranges listed in `tools/address-manifest.json`.

## 2. First milestone: whole-game inventory

Build an evidence matrix before selecting a narrow reverse-engineering target:

- executable and DLL hashes, exports, imports, strings, and module boundaries;
- base PAK archive entries and each patch revision separately;
- extracted resource families and parser coverage;
- all original and DXWnd save fixtures, with stage/progression notes;
- scripts, dialogues, levels, persons, items, combat, trade, travel, audio, UI, and rendering subsystems;
- available native entrypoints, probes, traces, and runtime launch constraints.

Use only `runtime/launcher/start-dxwnd.cmd` after preparing/resetting the disposable runtime; it launches the runtime copy prepared from configured `authoritative_dxwnd`.

## 3. Select bounded work by evidence

Choose the next subsystem from the inventory and user priority. Each slice must produce:

- a reproducible fixture or runtime scenario;
- source/archive/module provenance;
- stable IDs and observed inputs/outputs;
- native trace or explicit static-only status;
- a portable replay/model only after the native contract is recorded.

The door/render fixture in `fixtures/l1_3-door-254-110.md` is optional. Use it when the investigation reaches that subsystem; it is not a gate for the rest of the game.

## 4. Portable replay milestone

The current `replay/trace_validate` executable is only a compile-time smoke marker. The structural JSONL gate is `python tools/validate_trace.py <trace.jsonl>`.

The next replay implementation must report stable identity, kind/key tables, execution order, unresolved fields, and contradictions between traces for whichever subsystem was selected. Do not claim those reports from the current marker executable.

Current runnable scene viewer:
- `python -m replay.input_play --play` loads real `l1_3` resources and exposes the two record-backed Kotar checkpoints.
- `python -m replay.input_play --play l93_4` loads real `l93_4` resources and exposes the PORT_ONLY outside-to-placement walk and level-wide text-candidate panel.

- In either GUI mode, `V` or “Show inventory preview (PORT_ONLY)” toggles the static `inv_gui.scr` grid. Its 55px slot tiling is STRONG_INFERENCE; the separate item-art samples are not player inventory. Ownership, equipment, selection and native item-click semantics remain UNKNOWN.

For `l93_4`, arrow movement, the 96px proximity trigger, placement-to-text join, nearest-person speaker label, and native dialogue/VM behavior remain PORT_ONLY/UNSUPPORTED or UNKNOWN. `--smoke` remains pinned to the two record-backed `l1_3` Kotar checkpoints.

