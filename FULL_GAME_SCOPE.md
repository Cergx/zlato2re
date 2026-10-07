# Full-game reverse-engineering scope

This lab is for the entire GoldenLand 2 game, not only the door renderer.

## Runtime copies

Host-specific paths are kept in ignored `local/host.json` and resolved by
`automation.host_paths`. The `local/authoritative/*` directories are immutable
snapshots of the game and DXWnd installations; `local/legacy/zlato2` is
read-only reference material.

`runtime/disposable/base/` holds a project-local baseline prepared from those
snapshots. `runtime/disposable/work/` is the only writable game/DXWnd runtime.
Never launch or experiment directly from `local/`. Run
`python -m automation.disposable prepare` once, then `reset` before later runs.

## Launcher

Use only `runtime/launcher/start-dxwnd.cmd` after preparing/resetting the
disposable runtime. It derives the project root and launches
`runtime/disposable/work/dxwnd/dxwnd.exe` with its private profile.

Do not use `runtime/launcher/dxwnd_zlato2.lnk`; it is a historical shortcut
with machine-specific targets. Do not launch `GoldenLand.exe` directly.

## Resources

- `resources/unpacked/` is a legacy mixed working tree, not authoritative evidence.
- `local/legacy/zlato2/public/assets` is read-only legacy reference material.
- `resources/pak-manifest.json` records archive-entry hashes.
- `resources/pak-base-manifest.json` and `resources/pak-patch-manifest.json` keep base and revision variants separate.
- `tools/pak/` contains the JavaScript and original C# Burut PAK decoder sources plus the copied `BurutPak.exe/.fmt/.txt`.

The existing extracted tree failed the clean base verifier because it contains generated/revision-specific files and mismatches. Regenerate a clean stage before making archive-level provenance claims. The six `*.update.3.pak` files remain separate revision variants; never apply all patches as one authoritative overlay.

The launcher wrapper is the only supported runtime entrypoint. DXWnd and game
profiles operate on disposable copies; keep saves and all experiment outputs
inside project-local writable locations.


## Whole-game workstreams

1. Resource format and patch-overlay recovery.
2. Level/static/person/animation reconstruction.
3. Native executable and DLL ABI tracing.
4. Savegame and progression fixture matrix.
5. Runtime behavior traces across dialogue, combat, trade, travel, audio, UI, and rendering.
6. Clean-room replay and implementation only after native evidence.
