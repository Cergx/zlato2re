# Iteration 944 — static 14010D38 predicate map

Scope: read-only Server.dll static analysis. No runtime inference. Full Ghidra decompilation reused from `runs/movement757-route/route-helpers.txt:103-976`; full mapped Capstone x86/32 decode uses VA `0x14010D38`, exact body size4048 and extent `0x14010D38..0x14011D08`. Parent mechanically verified module SHA256 `418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837` and function SHA256 `06a00b72a795a1bff6ea6591dc296576148d1dba6f713fe80c72b6835d90234d`. Existing controls: `runs/movement757-route/route-byte-controls.json` and `route-byte-controls.txt`. Corrected an extra hex digit in the agent's module-hash transcription before recording.

## Caller/request contract

`14020444` passes `DAT_14088DA8` planner as ECX and Hero+0x5B0 as request pointer. It initializes request words:

- request+0/+4 = Hero+0x604/+0x608 (source/current cell)
- request+8/+0xC = Hero+0x60C/+0x610 (destination)
- request+0x14 = Hero+0x5C4 (footprint descriptor)

The source assignment is `14020444` decomp lines 139–148; destination mapping follows assignments there. In `14010D38`, request+0/+4 seed planner current x/y at `14010D88..9D`; request+8/+0xC are supplied to the planner-object setup call `140025AC` at `14010D5C..6A` and compared as goal x/y at `14011A9E..A6`. Request+0x14 is loaded into planner footprint-iteration pointer at `14010DF6..FA`; request+0x18 is footprint count. Do not conflate request+0x1C source actor ID with request+0x20 occupancy-allowance ID: Iteration944's sampled request is [282,90,276,114,0,footptr,9,22,5,routeptr,1,1], establishing source actor ID22 at +0x1C and destination/allowed occupancy actor ID5 at +0x20 for that request. The occupancy predicate compares against +0x20. Caller sets Hero+0x5DC=1 before call and clears after success; `14020444` full decompilation/body control at `runs/movement-slot1-fields/server-position-commit.txt` and `server-full-function-byte-controls.*`.

## First candidate gate (candidate x+1,y)

Instruction addresses below are Capstone-decoded VAs, not addresses inferred from the decompiler.

- World/query boundary callback: `14010DFF` indirect vtable+0x48 call fills stack boundaries; candidate x/y checks: `14010E02 test edi,edi` / `14010E04 jne 14010E0E`; `14010E0E test esi,esi` / `14010E10 ja 14010E1A`; `14010E1A cmp edi,[esp+0x14]` / `14010E1E jb 14010E28`; `14010E28 cmp esi,[esp+0x18]` / `14010E2C jb 14010E36`. Failed boundaries go to `14010F4A` (next candidate setup).
- Terrain/query: `14010E36..14010E45` invokes vtable+0x64 with `(x,y,0x100)`; `14010E48 test eax,eax`; `14010E4A jne 14010F47` skips occupancy/candidate insertion when callback result is nonzero.
- Footprint count loop: count from request+0x18 loaded `14010E54`; `14010E59 test eax,eax`; `14010E5B jle 14010EC9` means no occupancy footprint iteration for nonpositive count.
- Per-footprint adjusted candidate coordinates are written to planner+0x20/+0x24. Bounds: `14010E8C test ebp,ebp` / `14010E8E jl 14010EBD`; `14010E90 test ecx,ecx` / `14010E92 jl 14010EBD`; `14010E97 cmp ebp,eax` / `14010E99 jge 14010EBD`; `14010E9B cmp ecx,[ebx+0x54]` / `14010E9E jge 14010EBD`.
- Occupancy check: `14010EAF cmp ebp,-1`; `14010EB2 je 14010EBD` admits empty `-1`. Otherwise `14010EB4 cmp ebp,[esi+0x20]` compares to the request's occupancy-allowance ID; `14010EB7 jne 14010F4A` rejects a different nonempty occupant. The observed allowance is target5, not source22. Earlier message labeling `-1` impassable was withdrawn before evidence publication.

## Other seven swept-footprint edge cells

Each row's first compare `-1` and JE accepts empty cells; second compares actor key, JNE rejects the candidate. These are actual mapped check sites in the same 4048-byte body:

| occupancy `cmp -1` | empty-accept JE | compare request allowance ID | other-occupant reject JNE target |
|---|---|---|---|
| `14011048` | `1401104B -> 14011056` | `1401104D` | `14011050 -> 140110E2` |
| `140111DC` | `140111DF -> 140111EA` | `140111E1` | `140111E4 -> 14011277` |
| `14011370` | `14011373 -> 1401137E` | `14011375` | `14011378 -> 1401140A` |
| `14011511` | `14011514 -> 1401151F` | `14011516` | `14011519 -> 140115AC` |
| `140116B3` | `140116B6 -> 140116C1` | `140116B8` | `140116BB -> 1401174E` |
| `14011855` | `14011858 -> 14011863` | `1401185A` | `1401185D -> 140118F0` |
| `140119E6` | `140119E9 -> 140119F4` | `140119EB` | `140119EE -> 14011A74` |

## Frontier termination / goal / exploration limit

At `14011A74` the path frontier pop is `call 140029DC`; result is tested at `14011A81`, and `14011A83 je 14011CFC` returns zero when frontier pop says empty. `14011A89/8F` read popped x/y from globals `14089FC8/14089FCC`, and `14011A9E..14011AA6` compares them with request destination `[request+8]` and `[request+0xC]`; equal pair takes `14011B00` for path reconstruction. Otherwise `DAT_14089FD0` is read at `14011AA8`, incremented/written at `14011AAE/AB1`; `14011AB7 cmp ebp,0x834`; `14011ABD jle 14010DA0` continues expansion while old counter <= 0x834. Beyond that threshold, mode/config gating: request+0x10 at `14011AC3/AC6` (zero branches back to exploration at `14011AC8`); global pointer `1407FC14`, field+0x8C read/test at `14011ACE..ADA` (zero branches back at `14011ADC`); callback through `DAT_14088DC4` vtable+0x14 at `14011AE2..AEA`; zero result `14011AEF je 14011CFC` returns false; nonzero falls through to further expansion. Both concrete false exits converge at `14011CFC xor eax,eax; ... ret 4 at 14011D05`. These static termination options do not establish which one is taken in the P618 runtime.

## Terrain provider contract reused from Iteration757

`DAT_14088E30`'s runtime world API vtable+0x64 is GoldenLand.exe method `0x00426234`; `runs/movement757-route/host-route-grid-api.txt` lines 42–56 gives its decompilation, and `runs/movement757-trigger/observe.py` lines 14–28 records loaded-byte identity and backing layout. It receives x,y,mask and returns the selected quadrant flag:

`column = (*(uint32_t **)(this+0x330))[x>>1]; flags = *(uint32_t *)(column+(y>>1)*0x28); return flags & (mask << ((x&1)+2*(y&1)));`

API `+0x328/+0x32C` are width/height; `+0x330` points to x-pair column pointers, each column storing packed 32-bit terrain flags for y-pairs at stride `0x28`. The `14010D38` call passes mask `0x100`; nonzero result branches at `14010E48/4A` to skip that candidate. This is a terrain-cell flag gate, separate from occupancy grid `DAT_14088DAC`. Iteration757's captured terrain patch was bounds `[54,64,80,90]`, dimensions `100x118`, with loaded API bytes matched to the immutable host. Those patch coordinates/results do not cover Iteration944's observed source `[282,90]` and destination `[276,114]`; no terrain classification of the actual failed route is claimed without its captured provider data or callback branch result.

## Evidence boundary


This is a static map for selecting branch probes, not a synthetic path matrix and not a claim about which Iteration944 runtime predicate failed. Callback semantics and backing representation are established above; parent runtime must associate captured callback inputs/results or frontier result with the branch path before attributing actual root cause.