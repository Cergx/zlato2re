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

## Disposable native UI input

`tools/_native_menu_input.py` starts from the main-menu visual gate. Use
`CLICK@x:y` for the verified move-and-hold mouse click, and
`CLICK@x:y*count` to repeat an advance click before one capture. `1`–`9`
inject virtual-key events; `SCAN:n` injects scan-code events. The old
2026-10-26 failure note is superseded: Iteration1246 confirmed native top-row
`DIK_1`/`DIK_2` (scan codes `0x02`/`0x03`) on Kotar pages. Each was one
press/release, gated on the live game HWND being foreground, the current
screenshot/page, same-session Kotar identity, and read-only `LastPhrase`/
`LastAnswer` samples. Recheck the page before every next key. This proves only
the tested top-row Kotar path, not numpad or all dialogues. If foreground or
page identity cannot be confirmed, send no key; never blindly retry an
input with unknown outcome.

For current phrase/reply keys, first use the read-only Server D_Say/D_Answer
list probe. `tools/native_kotar_route.py --observe-only` opens the fresh Kotar
dialogue and records its first gated `server_dialog` context, then stops before
any reply input. The context includes the dynamically read Server pointer,
active/generation/caller, D_Say head, close flag, and a cycle-checked list of
at most 16 `{next,key}` nodes. `phrase_key` is the first key and `reply_keys`
are the remaining keys. `empty`, `no_server_context`, `read_error`, `cycle`,
and `node_limit` are distinct; only a terminated nonempty list is `ok`. Join
keys to localized text with
`replay.dialogue_entry.page_text(pak_sdb, phrase_key, reply_keys)`.
`--check-observation` classifies this as `OBSERVED_ONLY` only when the page,
named Server-list fields, and empty event list all pass; it does not treat an
empty D_Say list as a claim that the screen is not a dialogue page.

For keyboard selection, use the top-row DIK mapping only after rechecking the
same foreground window, screenshot/page, Kotar identity, and named state; the
existing `--execute` route uses mouse reply selection and is not that path.
An empty list does not prove that no visible dialogue page exists; use the
named runtime-variable `LastPhrase`/`LastAnswer` probe and supported CScript
evaluator to bind such a page. A bounded text scan confirms text, not reply
IDs. See the `goldenland-server-dialog-state-probe` and
`zlato2re-runtime-vars-memory-decode` instructions.
The default settle is one second after each action; use `--settle-seconds 0` for an
immediate screenshot after the action.

The `DRAG@x:y` spelling remains accepted for older recorded sequences; it does
not drag an item.

`BURST@x:y*15` is the one-hover dialogue-scroll primitive: it points once at
the explicit target, then sends 15 left down/up pairs at 3 Hz (about 5 s) without
returning the cursor to the origin. It is the mandatory dialogue-scroll form, not a reply selector: a burst can
cross reply rows and must be followed by a fresh page/state check. Exactly 15
clicks at 3 Hz are accepted; any other count or rate is refused.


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

## Limited-use item-move and native-capture differential

`tools/item_move_audit.py` has **limited optional operational use**, not general
adoption. The 2026-11-06 calibration completed useful differential runs but did
not perform the designed matched A/B comparison; setup cost dominated and no
general speedup is established. Use it only for placed item-command triage or
the three retained Kotar capture stages (`early_reply_0x3AAD`,
`stage2_reply_0x31B4`, `terminal_reply_0x3583`). It is not a check for the
repeat reply `0x321A`, uncaptured behavior or general inventory parity, and a
PASS is not acceptance or native causality. Trigger: only when the question is
one of those three stages or placed item-command triage; otherwise use the
existing Ghidra/static/native path.

It is limited to placed replies that carry item commands, or an already captured
Kotar route stage whose Hero owner rows resolve. It never launches the game or
mutates game state.

```console
python tools/item_move_audit.py list
python tools/item_move_audit.py placed --level l10_1 --x 210 --y 125 --reply 7629
python tools/item_move_audit.py capture-check --capture PATH --stage terminal_reply_0x3583
```

`list` enumerates the packaged placed item-command surface (9 rows in the
current corpus; the counts are context-bound, not a reachability census).
`placed` decodes the selected reply's raw tag-48 node, resolves the technical
name/template, applies the supported owner move and refuses on mismatch.
`capture-check` requires the capture identity and foreground gates, resolved
current/equipment role bindings, stable rows, and current-owner parsed ==
native `raw_0xc0` == snapshot `raw_0xC0` agreement. Equipment rows are only
resolution/role-checked, not raw-verified. It checks the five sample
edges, runs the ordinary `python -B -m replay.kotar_terminal` child with UTF-8
I/O and `inspect` before and after, and compares the printed owner rows.
Injections (`--inject omit|duplicate|amount|reference|role|snapshot|consumer`)
must exit 1; missing files, unknown stages or empty row sets exit 2. It prints
one bounded JSON summary (under 4 KB for these captures), not the raw 700 KB
capture.

Limits: one observer supplies the capture; the tool does not establish handler
execution count, which duplicate branch executed, native causality or
persistence. Equipment parity in the port remains unavailable. An absent or
ambiguous capture is unresolved, never a pass.

## Reusable native state gates

`automation/native_state_gates.py` contains the page/text diff, dynamic dark
reply point, context generation/caller, unique Client/Server target join, and
raw/parsed owner-multiset gates. `automation/native_kotar_acceptance.py` decides
the input gates and `H1_NO_ITEM_DELTA`/`H2_ITEM_DELTA`/`REFUSED` result.
`tools/native_kotar_route.py` is the maintained runner; event evidence belongs
under `runs/` and is never the code location. See
`docs/NATIVE_KOTAR_STATE_ROUTE.md` for references, invocation and limits.

Trigger: a hypothesis requires original Kotar runtime evidence and a supported
route exists; run the automated acquisition path and retain its fixture before
claiming parity. Two fresh initial runs passed; one repeat reply produced no
item delta (H1). This is not universal dialogue automation, does not prove
executed reply ids, `Kotar_povtor`, native causality or general nonduplication,
and must not be extended to another repeat `0x321A` without a new question.

```console
python tools/native_kotar_route.py --validate-only
python tools/native_kotar_route.py --execute --output runs/native-kotar-route-<fresh-id>
```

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
