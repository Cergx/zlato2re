# Ghidra MCP: optional interactive lookups

## Decision and scope

Use GhidraMCP when an interactive function, reference, or program-metadata lookup materially shortens a bounded static-analysis task. It complements—not replaces—the reproducible scripts in [`tools/ghidra/README.md`](../tools/ghidra/README.md), headless dumps, native probes, or evidence validation. MCP/decompiler output is static-tool output, never proof of native behavior. There is no requirement to use MCP in every iteration.

## Pin and installation provenance

- Upstream: [bethington/ghidra-mcp v6.0.0](https://github.com/bethington/ghidra-mcp/releases/tag/v6.0.0), annotated tag resolving to commit `8cd2078e10b9ba28b188cb84ce5b9051a904b995`. GitHub reports the tag as **unsigned**; asset hashes below, not a signature, identify the downloaded release files.
- Official release assets: `GhidraMCP-6.0.0.zip`, SHA-256 `867731de27d5143632a010943b907a6485dd54d0e19729e2f85ee9f692c99873`; `ghidra_mcp_bridge-6.0.0-py3-none-any.whl`, SHA-256 `71939a890009826664720166d8f786f3a2ea2460f7effcd83c73759ba4241334`.
- The Ghidra extension is installed in the user Ghidra 12.1.2 extension profile. The Python bridge and downloaded assets are under ignored `.omp/tooling/ghidra-mcp-6.0.0/`; the bridge uses its isolated venv, not another system Python.
- Validated host versions: Ghidra 12.1.2; Temurin JDK 21.0.8+9; Python 3.13.14; OMP 18.8.6; `ghidra-mcp-bridge` 6.0.0; MCP SDK 1.30.0.

No global OMP config was changed. The ignored project-local `.omp/mcp.json` contains the stdio bridge command and `http://127.0.0.1:8089` endpoint. It enables lazy loading with default groups `listing,function,program`, requires explicit program selectors, disables bridge debugger tools, and sets the script gate to false. The backend launcher below independently sets `GHIDRA_MCP_ALLOW_SCRIPTS=0`, binds only to loopback, and limits file endpoints to resolved `project_root`; it clears any inherited auth token for this local anonymous loopback instance. Do not widen the file root to an authoritative or legacy input.

## Start and select a program

From a CMD prompt at the repository root, start the backend in the foreground:

```cmd
tools\ghidra\start_mcp_backend.cmd
```

The launcher resolves `project_root` and `ghidra_home` using `automation.host_paths`, opens the existing `runtime/ghidra_proj/cli_p.gpr` project, selects `/Client.dll`, and binds the Ghidra backend to `127.0.0.1:8089`. Leave that process running while using the bridge. Stop it with Ctrl+C. Do not start a second backend on the same port or open the same Ghidra project concurrently in another process; use a separate project copy if concurrency is necessary.

The OMP connection is configured in ignored `.omp/mcp.json`. Program-scoped calls must pass `program="Client.dll"`; with strict routing enabled, omitting the selector returns a missing-selector error rather than silently using the active program. With `--lazy`, the default groups are loaded first; use `load_tool_group("xref")` only when references are needed.

## Verified positive control and useful query

A real MCP stdio client, using the project-local bridge configuration, connected to the `cli_p` Ghidra backend and returned:

```text
get_function_by_address(program="Client.dll", address="0x120BE808")
Function: FUN_120be808 at 120be808
Entry: 120be808
Body: 120be808 - 120bec59
```

This matches the existing headless-derived positive control in `evidence/client-shader-20261004.json` (`FUN_120BE808`, body `0x120BE808..0x120BEC59`). Loading the `xref` group and querying `get_function_xrefs(program="Client.dll", address="0x120BE808")` returned:

```text
From 120c024a in FUN_120c01e4 [UNCONDITIONAL_CALL]
```

That address agrees with the existing static evidence `native_client_resource_constructor_false_weather_candidate_20260914` in `evidence/native-lvl-binary-blocks.json`. This only demonstrates a reference lookup and reproduces an existing static fact; it adds no behavioral claim. The call without `program` was rejected by strict routing. Initial lazy loading registered 88 of 215 Ghidra tools; loading `xref` added 13 tools. No debugger tools appeared.

Program metadata reported `Client.dll`, x86/`x86:LE:32:default`, image base `0x12000000`, 2,114 functions, and memory size 1,445,628 bytes. The configured authoritative `Client.dll` hashes to `fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16`, matching the existing project identity. The Ghidra program's stored executable-path metadata still contains the old source-machine import path; that field is provenance, not a current path to resolve or execute. The MCP metadata response does not provide an independent SHA-256 for the stored Ghidra database, so do not claim it independently hashed the database binary.

## Evidence and fallback

Record the MCP release/version, backend and program selector, queried addresses, exact output, current binary hash/image base, and the headless evidence used for comparison. Preserve disassembly/headless controls for static claims. Any behavioral claim still requires the project's observing runtime/evidence process. Do not turn an MCP result into new RE conclusions without independent validation.

For repeatable dumps or if the bridge/backend is unavailable, use the existing headless commands and scripts in [`tools/ghidra/README.md`](../tools/ghidra/README.md). MCP is an optional interactive convenience, not a dependency of headless analysis.

## OMP reload and rollback

This OMP session was already running before `.omp/mcp.json` was added; its current tool registry is empty, so OMP discovery is **not yet active in this session**. After starting the backend, run `/mcp reload` in the active OMP session (OMP 18.8.6 refreshes the connection and tool registry). If that command is unavailable in the current session, exit and relaunch from the repository root with `.omp/omp-project.cmd`. Do not describe OMP tools as available until they appear in that session.

To roll back, stop the backend with Ctrl+C, remove only the `ghidra-mcp` entry from ignored `.omp/mcp.json`, remove ignored `.omp/tooling/ghidra-mcp-6.0.0/`, and uninstall `GhidraMCP` from the user's Ghidra 12.1.2 extension profile. Keep the existing `runtime/ghidra_proj/` project and all game/DXWnd/legacy inputs untouched.
