# PAK toolchain

`local/host.json` configures the default source as `authoritative_zlato22/Data`. A positional
data directory overrides that default; output defaults to `dist/stage`.

```text
node tools/pak/extract-pak-tree.mjs --patch=sdb.update.3.pak
```
`verify-pak-tree.mjs` validates the base tree or base plus one selected patch:

```text
node tools/pak/verify-pak-tree.mjs dist/stage resources/pak-base-manifest.json resources/pak-patch-manifest.json --patch=sdb.update.3.pak
```
Without `--patch=...`, no update archive is overlaid. This avoids falsely treating the six update archives as one revision.

`generate-pak-manifest.mjs` creates the per-archive entry/size/SHA-256 manifest. `verify-pak-tree.mjs` validates a selected staged tree against a manifest-derived merge.

The JavaScript wrappers and C# decoder files are copied from `G:/ws/zlato2`. The extractor wrapper is intentionally adapted to use the local `csharp/BurutPak.exe` and explicit patch selection.
