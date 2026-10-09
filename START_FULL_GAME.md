# Full-game startup

The lab is not a renderer-only project. Start with `FULL_GAME_SCOPE.md`, then use this order.

## Runtime check

1. Verify `runtime/manifest.json` and `runtime/inventory.json`.
2. Refresh the inventory with `python tools/snapshot_runtime.py` immediately before tracing.
3. Keep configured authoritative inputs immutable; experiment only on copied saves in `runtime/disposable/work`.
4. Prepare once with `python -m automation.disposable prepare`; use `reset` before later runs, then launch only through `runtime/launcher/start-dxwnd.cmd`.
5. Confirm the process and loaded `version.dll` use `runtime/disposable/work`, not configured authoritative or legacy roots.
6. Record the selected save and compare hashes against the inventory.

## Resource check

1. Read `resources/manifest.json`.
2. Do not recreate `resources/unpacked/` or any junction. Read legacy assets directly through configured `legacy_zlato2`.
3. Use `resources/pak-manifest.json` for archive-entry hashes.
4. Treat `resources/pak-base-manifest.json` and `resources/pak-patch-manifest.json` as separate variants; never merge all updates.
5. Generate a clean base stage, or a base stage plus exactly one selected patch, before verification.
6. Use `tools/pak/` sources and `BurutPak.exe` to stage and verify the selected variant.

## Reverse-engineering order

- inventory all game modules and resources;
- build save/scene fixtures across the whole game;
- record native registration and execution traces;
- only then implement portable replay/model code;
- port confirmed behavior into zlato2 last.

The renderer recorder is one optional workstream inside the full-game scope, not the startup gate.
