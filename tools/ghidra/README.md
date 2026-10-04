# Ghidra headless scripts

These are tracked deliberately: each took several compile-fix rounds against this
host's Ghidra build, and `.tmp/` is gitignored.

## Projects

`runtime/ghidra_proj/` (gitignored — local cache, large binaries):

| project | program |
|---|---|
| `srv_p3` | `Server.dll` (base `0x14000000`) |
| `cli_p`  | `Client.dll` (base `0x12000000`) |
| —        | `GoldenLand.exe` (base `0x400000`) — **still to import** |

## Invocation

The **project directory must not contain a leading `.`** — Ghidra rejects it with
`Path element starting with '.' is not permitted`, which silently wasted a run.

```sh
"C:/Users/serfe/AppData/Local/ghidra_12.1.2_PUBLIC/support/analyzeHeadless.bat" \
  "G:\ws\zlato2re\runtime\ghidra_proj" cli_p \
  -process "Client.dll" -noanalysis \
  -scriptPath "G:\ws\zlato2re\tools\ghidra" \
  -postScript DispatchDump.java 0x120be808
```

First-time import of a module:

```sh
... analyzeHeadless.bat "G:\ws\zlato2re\runtime\ghidra_proj" cli_p \
  -import "G:\ws\zlato2re\runtime\disposable\base\game\Client.dll" \
  -scriptPath "G:\ws\zlato2re\tools\ghidra" -postScript DispatchDump.java 0x120be808
```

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
Function containing `addr`: name, entry, body range, size, signature, callers.
Use for establishing a candidate boundary (still a *candidate* — validate by
forward-decode before believing it).

### `FindCsLoader.java`
Heuristic sweep for container readers. **KNOWN TOO LOOSE** — returns dozens of
hits clustered in the CRT/thunk region at the image base. Kept as a record of the
negative; do not treat its output as a shortlist.

## Open work

The `.cs` dialogue loader is **not yet located**. The correct next route is
**route A: trace `%s.cs` path construction** (the corpus naming pattern
`l<level>_<sub>.<npc>.<name>.age.cs` gives a greppable anchor), follow the returned
buffer to its consumers, then read those bodies. String proximity is not a call
chain — require a real function boundary and proven reachability before naming
anything "the loader".