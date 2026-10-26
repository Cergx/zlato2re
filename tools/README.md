# Tools

`address-manifest.json` is the only prompt-facing disassembly index. Scripts should read the full disassembly locally and extract only requested address ranges.

Planned utilities:

- range extractor: address manifest -> bounded disassembly text;
- trace normalizer: JSONL -> stable ordinal/resource ordering;
- queue diff: compare two traces while ignoring raw pointers;
- frame pair checker: verify camera/animation/frame metadata before pixel diff.

No utility may silently convert an `INFERRED` claim into a native fact.

`tools/re_workflow.py reported` checks result marker structure and timestamps,
but does not independently judge the content or bridge receipt. The parent must
verify both before acknowledgement. A recorded
`execution_completed_content_incomplete` attempt blocks acknowledgement until
protocol-authorized recovery resolves that failure; a well-formed block alone
cannot clear it.

## Bounded external-reference intake

`reference/external/gltools` is immutable, untrusted CTPAX-X material. Never run
its supplied executable. Provenance and comparisons live under `evidence/`.

```powershell
$pakData = python -m automation.host_paths --get pak_data_dir
python tools/ctpax_pak_compare.py --output evidence/ctpax-pak-intake-20261007.json "$pakData\scripts.pak" "$pakData\engineres.pak"
python tools/csx_ctpax_diff.py --out runs/20261007-ctpax-verified --fixtures 23
```

The PAK command is a source transcription of `unglpak.bms`, not QuickBMS execution.
Reference agreement is not native proof. See `docs/AUTONOMOUS_WORKFLOW.md`
for bounded milestone/controls/mutation requirements.

The CSX command compiles the project-local copied/adapted row harness with an
installed compiler. It SHA-verifies selected extraction-tree fixtures against
PAK payloads before comparing them; `.tmp/patched` is only a selection index.
It reports both palette-convention and opaque-TGA-export RGBA metrics, first
prefill divergence, and a mutation-proved unmatched-low-fill control. It does
not change the current decoder. Curated results: `evidence/ctpax-csx-intake-20261007.json`.

## Real scenario checkpoint oracle

```console
python tools/scenario_oracle.py --output evidence/scenarios/startup-kotar-diff.json
python tests/test_scenario_oracle.py
```

The native checkpoint is the pinned startup-Kotar screenshot and recorded input
run. The port checkpoint executes the current `dialogue_for_level` UI text
source. The machine-readable diff compares exact text coverage (ignoring line
wrapping), not dialogue-state execution or whole-frame rendering. Exit 1 means
a measured coverage gap; exit 0 requires exact coverage. The current l1_3 source
returns no lines, so this real checkpoint intentionally reports a gap.
Unknown positions, facing, quest/inventory state and incomplete filesystem
observations remain unavailable; the oracle never manufactures them.
