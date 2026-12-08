# Ghidra headless scripts

The host-specific Ghidra installation is configured by `ghidra_home` in ignored
`local/host.json`. Copy `config/host.example.json` to that file on a new machine.
The scripts here are tracked; Ghidra project data stays under ignored runtime
directories.

## Projects

Known project selectors for `run_readonly_project_copy.py`, under the local
`runtime/ghidra_proj/` cache (gitignored; not provisioned by a fresh checkout):

| project | program |
|---|---|
| `srv_p3` | `Server.dll` (base `0x14000000`) |
| `cli_p` | `Client.dll` (base `0x12000000`) |
| `host_action_full` | `GoldenLand.exe` (base `0x400000`) |
| `host_dialogue` | `GoldenLand.exe` (base `0x400000`) |

Discover the configured root and supported selectors without launching Ghidra:

```powershell
python -m automation.host_paths --get project_root
python tools/ghidra/run_readonly_project_copy.py --help
```

Before importing, check for the selected `<project>.gpr` file and
`<project>.rep/` directory beneath that root's `runtime/ghidra_proj/`; reuse an
existing analyzed project through the copy runner. Both EXE selectors are already
supported, not pending imports. Help output and cache presence do not establish
program identity, analysis completeness or query success; the query's manifest,
positive control, content hashes and cleanup checks still matter.

## Invocation

No element of the Ghidra project path may start with `.`. Ghidra rejects a path
such as `.tmp` with `Path element starting with '.' is not permitted`. Use an
ordinary project directory under `runs/` or `runtime/`.
From the repository root in PowerShell:

```powershell
$ghidra = python -m automation.host_paths --get ghidra_headless
$root = python -m automation.host_paths --get project_root
$game = python -m automation.host_paths --get authoritative_zlato2
& $ghidra (Join-Path $root "runtime/ghidra_proj") cli_p `
  -process "Client.dll" -noanalysis `
  -scriptPath (Join-Path $root "tools/ghidra") `
  -postScript DispatchDump.java 0x120be808
```

For a bounded, hash-checked read-only query against a disposable project copy, use
`python tools/ghidra/run_readonly_project_copy.py --run-id <id> --project-name <name> --script-name <script> --address <VA>`.
Supported projects: `srv_p3`/`Server.dll`, `cli_p`/`Client.dll`, and the two imported
host projects `host_action_full`/`host_dialogue` (`GoldenLand.exe`). The runner
rejects locked source projects and unsafe paths, captures a manifest before launch,
uses `shell=False` with a 180-second timeout and bounded logs, then verifies the
query marker, per-file content hashes, and cleanup. Its disposable project and
captured logs remain under `runs/<id>/`.

Add up to seven repeatable `--additional-address <VA>` arguments to run the same
script for several distinct addresses in one headless session. For example:

```powershell
python tools/ghidra/run_readonly_project_copy.py --run-id example-batch --project-name srv_p3 --script-name DispatchDump.java --address 0x1401d99c --additional-address 0x1403A010
```

The manifest records every address and its marker; a missing marker fails the
whole query, including `--finalize-existing`. The common 180-second deadline and
2 MiB log limit apply to the entire batch, so split large dumps. Markers establish
that the requested query was observed, not that decompilation is complete or that
its claims are correct. Full logs remain on disk; inspect only relevant ranges.

For `DispatchDump.java`, supply function-entry VAs: the script may resolve a
containing function, but the runner verifies its entry marker and does not accept
arbitrary interior addresses.

`--offline-verify-original-logs` is a marker-only re-check, not return-code,
content-hash or cleanup acceptance. For a run with a manifest it verifies the
manifest's saved query list and saved script, so omitting an address on the
command line cannot narrow the batch; a differing CLI list is reported as
`cli_addresses_ignored`. A log directory without a manifest verifies the
explicitly supplied addresses only and reports `request_source: explicit`.

First-time import only when no reusable project for the module is available:

```powershell
& $ghidra (Join-Path $root "runtime/ghidra_proj") cli_p `
  -import (Join-Path $game "Client.dll") `
  -scriptPath (Join-Path $root "tools/ghidra") `
  -postScript DispatchDump.java 0x120be808
```

Keep imported binaries and analysis projects outside immutable `local/` inputs.
Output arrives on `INFO  <Script>.java> ` prefixes; strip those to read it.

## Scripts

### `DispatchDump.java <entryAddr>`
Dumps the decompiled C for the function at/containing `<entryAddr>`, then every
string-literal reference in its body with the referencing instruction.

**This is the high-value one.** It recovered the entire person-script grammar in a
single run — helper identities, field order, optional-key gating, the wildcard
path and an exception string — after a dozen capstone instruction-stepping turns
had produced nothing usable. It also produced `FUN_120BE808`'s prologue defaults
and the float32 narrowing that closed the shader float question.

Compile notes (this build):
- `Address.add(int)` and `memory.getByte()` are the API to use; `getBytes(...)`
  into a `byte[]` fails to compile (needs a `Buffer`).
- do not call `ins.getOpcode()` — not available in this build.

### `FuncAt.java <addr>`
Function containing `addr`: name, entry, body range, signature and callers, plus
references to the function entry. If no function contains the address, it prints a
bounded nearby instruction listing without modifying the program. Use for locating
candidate boundaries; validate by forward-decode before assigning ownership.

### `VtableSlotDump.java <vtableAddr>`
Reads the function pointer at vtable slot `+0x0c`, prints its four bytes and
target, and reports a bounded target function's instructions and decompilation.
If the target has no function boundary, it creates one inside a Ghidra
transaction and rolls the transaction back before exit. Use with the
read-only project-copy runner, e.g. `--script-name VtableSlotDump.java --address
0x1408c410`. This queries one supplied table/slot only; it is not a vtable
census or proof that other instances use the same table.


### `CoreFieldRefs.java <positiveControlAddr>`
Scans executable Server instructions for direct base-register-plus-scalar
displacements `+0x1a64` and `+0x1a48`, reports candidate owning functions and
decompiles them. The supplied address must be inside a function containing at
least one such field operand; this serves as a positive control. Use with the
read-only project-copy runner, e.g. `--script-name CoreFieldRefs.java --address
0x140311d8`. The scan counts instruction candidates, not object-class identity
or semantic consumers; review each owner and its call path. Output is capped and
reports truncation explicitly.

### `ServerCallbackProviderRefs.java <callbackFieldAddr>`
Queries xrefs to the single callback global `0x140891bc` and its observed
`+0x98` field, and reports the two image dwords without modifying the
program. Intended only to trace the callback site already recovered in
`FUN_14034d3c`; this is not a vtable census or evidence that a target is called.
The read-only copy runner accepts this script and checks the exact query marker.

The script was added after broad disassembly text output could not reliably
cover the full module. It is a targeted query, not a general reference census.

### `GlobalDataRefs.java <address>`
Prints up to256 Ghidra references to one supplied data address, with the source
instruction and containing function. Use with
`--script-name GlobalDataRefs.java --address 0x14088dac` through the read-only
project-copy runner. It is a focused direct-reference query; absent results do
not refute computed aliases or indirect accesses.


### `FindCsLoader.java`
Heuristic sweep for container readers. **KNOWN TOO LOOSE** — returns dozens of
hits clustered in the CRT/thunk region at the image base. Kept as a record of the
negative; do not treat its output as a shortlist.

## Open work

The bounded open question is how a parsed source-level API identifier becomes
evaluator operation `0x30` with its numeric registry ID, and whether that path
executes L1_3's `RS_StartDialog` call. Iteration970 established that shared
context slot `+0x0c` resolves a context value, while operation `0x30` performs
ID-based registry dispatch with argument preparation. The source-token mapping,
L1_3 path selection and connection to the strict port consumer remain unknown.
Reuse `evidence/product-iteration-970.json` and its linked `runs/iteration970-*`
logs; do not repeat the vtable-slot or registry queries.
