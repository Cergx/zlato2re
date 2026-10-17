# Ghidra headless scripts

The host-specific Ghidra installation is configured by `ghidra_home` in ignored
`local/host.json`. Copy `config/host.example.json` to that file on a new machine.
The scripts here are tracked; Ghidra project data stays under ignored runtime
directories.

## Projects

`runtime/ghidra_proj/` (gitignored — local cache, large binaries):

| project | program |
|---|---|
| `srv_p3` | `Server.dll` (base `0x14000000`) |
| `cli_p`  | `Client.dll` (base `0x12000000`) |
| —        | `GoldenLand.exe` (base `0x400000`) — **still to import** |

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

First-time import of a module:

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

### `CoreFieldRefs.java <positiveControlAddr>`
Scans executable Server instructions for direct base-register-plus-scalar
displacements `+0x1a64` and `+0x1a48`, reports candidate owning functions and
decompiles them. The supplied address must be inside a function containing at
least one such field operand; this serves as a positive control. Use with the
read-only project-copy runner, e.g. `--script-name CoreFieldRefs.java --address
0x140311d8`. The scan counts instruction candidates, not object-class identity
or semantic consumers; review each owner and its call path. Output is capped and
reports truncation explicitly.

The script was added after broad disassembly text output could not reliably
cover the full module. It is a targeted query, not a general reference census.

### `FindCsLoader.java`
Heuristic sweep for container readers. **KNOWN TOO LOOSE** — returns dozens of
hits clustered in the CRT/thunk region at the image base. Kept as a record of the
negative; do not treat its output as a shortlist.

## Open work

The bounded open question is whether the parsed generic core-script object
reaches an interpreter operation that dispatches named script APIs such as
`RS_StartDialog`, and whether the loader's `%s` path source selects L1_3.
Iteration968 links generic parse/context execution to a node evaluator and
separately links the registered `RS_StartDialog` handler to its OpenDialog
consumer; the bridge and L1_3 path selection are not established. Reuse
`evidence/product-iteration-968.json` and the `runs/iteration968-*/` logs before
querying again.
