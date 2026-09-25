# Full-game reverse-engineering scope

This lab is for the entire GoldenLand 2 game, not only the door renderer.

## Runtime copies

- `runtime/original-game/` junction -> `E:\\Games\\zlato2`
  - untouched executable and DLLs;
  - original `Data/` archives;
  - original saves in `Saves/`;
  - original screenshots and configuration.
- `runtime/dxwnd-game/` junction -> `E:\\Games\\zlato22`
  - the runtime copy launched through DXWnd;
  - extra `dxwnd.ini`;
  - neural-built `version.dll` forcing 100% system scale;
  - additional staged saves.

Do not modify either target through the lab. Copy a save before experiments.

## Launcher

The supplied shortcut is `G:\\ws\\zlato2\\dxwnd_zlato2.lnk`.

Lab copies:

- `runtime/launcher/dxwnd_zlato2.lnk`
- `runtime/launcher/start-dxwnd.cmd`

Resolved target: `E:\\Games\\dxwnd\\dxwnd.exe /R:1`, working directory `E:\\Games\\dxwnd`.

Caveat: launch wrapper still depends on the installed DXWnd at that path.
## Resources

- `resources/unpacked/` junction -> `G:\\ws\\zlato2\\public\\assets`; currently a legacy mixed working tree, not clean evidence.
- `resources/pak-manifest.json` records archive -> entry sizes and SHA-256.
- `resources/pak-base-manifest.json` and `resources/pak-patch-manifest.json` keep base and revision variants separate.
- `tools/pak/` contains the JavaScript and original C# Burut PAK decoder sources plus the copied `BurutPak.exe/.fmt/.txt`.

The existing extracted tree failed the clean base verifier because it contains generated/revision-specific files and mismatches. Regenerate a clean stage before making archive-level provenance claims. The six `*.update.3.pak` files remain separate revision variants; never apply all patches as one authoritative overlay.


The shortcut is the authoritative launch path. Do not replace it with a direct `GoldenLand.exe` launch: the original game does not render correctly on this system without DXWnd and the 100%-scale `version.dll` setup.


## Whole-game workstreams

1. Resource format and patch-overlay recovery.
2. Level/static/person/animation reconstruction.
3. Native executable and DLL ABI tracing.
4. Savegame and progression fixture matrix.
5. Runtime behavior traces across dialogue, combat, trade, travel, audio, UI, and rendering.
6. Clean-room replay and implementation only after native evidence.
