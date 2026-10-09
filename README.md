# zlato2re

Full-game native reverse-engineering lab for GoldenLand 2. Whole-game inventory and native runtime setup come first; door/render tracing is optional.

## Start

Read `START_HERE.md` from the repository root. Do not use a machine-specific startup path.

The first milestone is whole-game inventory and native runtime setup. Door/render tracing is one optional bounded workstream among scripts, dialogue, combat, travel, audio, UI, resources, and other engine behavior.

The project resolves host-local inputs from ignored `local/host.json` through `automation.host_paths`. Its immutable baseline and writable game/DXWnd runtime are `runtime/disposable/base` and `runtime/disposable/work`; legacy content is read directly through configured `legacy_zlato2`.

## Split

- `probe/`: Windows x86 in-process instrumentation. ABI-sensitive. C++ only.
- `replay/`: portable trace model and offline validators. No x86 ABI dependency.
- `tools/`: Python utilities for address-window extraction, JSONL normalization, and pixel comparison.
- `evidence/`: saved traces and observations, never source-of-truth prose.
- `fixtures/`: small scene manifests and frame metadata; large assets stay outside this project.
- `docs/`: focused technical notes.

## Historical source-machine locations (provenance only)

These source-machine paths are historical references, not current inputs for automation:

- Original port: `G:\ws\zlato2`
- Native disassembly: `G:\ws\zlato2\.tmp\Client.full.dis`
- Existing findings: `G:\ws\zlato2\findings\native-render.md`

`evidence/example.trace.jsonl` is synthetic schema smoke data only. It is not native evidence: the pointer, object bytes, depth key, and runtime hash are deliberately non-authoritative.

Never copy the full disassembly into prompts or this repository. Use the address manifest and request only the needed ranges.
