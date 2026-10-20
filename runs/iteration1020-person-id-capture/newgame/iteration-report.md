# Iteration1022 — RE-C029 r4 — the preload question, discriminated

**Cycle**: RE-C029 revision 4 (G6, N=3 new starts, review baseline 1021) — 1 of 3 r4 new-interval starts consumed.
**Outcome**: a decisive redirect. No production code changed.

## The startup window could not be armed — and the cause is recorded

The module-load arming was implemented and exercised, but the **client's LOAD_DLL stop is unreachable through
this launch chain**: the game process is created by DXWnd, so the runner only learns the game pid *after* the
client has already been loaded. The run shows it exactly — 19 LOAD_DLL events were seen and every one was a
32-bit **system** dll (`0x61780000`, `0x759e0000`, `0x70000000`, …), while the **client's** load event, the one
at base `0x12000000`, is absent because it happened before the attach.

Covering the startup needs the game created under the debugger (`DEBUG_ONLY_THIS_PROCESS`) or a loader hook —
an instrument change, not a re-run.

## The decisive census

A read-only scan of the target's 32-bit address space for the packaged person ids, taken **twice in the same
session**: before the drive (the level is not loaded) and after it (the l1_3 library room is loaded, its NPCs
on screen).

| | scanned | `persons\` prefix | level person ids |
|---|---|---|---|
| **before the drive** | 10 MB | present at `0x3a00028` | **absent** |
| **after the drive** | 113 MB | `0x3a00028`, `0x421303a`, `0x10439688`, `0x105653a4` | `L0.P741_priest1` at `0x42dd5c0` / `0x1046a8f4` / `0x105a0710` / `0x10e7794c`; `L1_3.P1_Kotar` at `0x40aeb38` / `0x42dbcf8` / `0x1046aca8` / `0x10562de1`; `L0.P744_oficer1` at `0x10579c64` / `0x10b595f4` / `0x10c8e7e8`; `L1.P618_Svet_1Zav` at `0x1046b005` / `0x109eeb0c` / `0x10d64be0` |

The liveness control (`0x1202E1FC`) fired **3205 times** in the same session while the two appearance sites
fired **zero times**.

**Conclusion.** The client does **not** preload the level's person data. The ids enter the client's memory at
**level load**, and they are the **server's** — the same ids the save's `L1_3` `BT_ENTS` chunk carries. The
`scripts\persons\<id>.scr` → `res_name` → `persons\<res>\<res>.pad` + animation sheets chain is **not executed**
while that happens.

So the missing thing is **not** the person id — it is already in the client's memory, and the census
addresses are the join — but the **resource** the delivered id maps to, which is the field the chain would have
resolved into a family. The exemplar family `L0.P1035_Siger` and the `PAD ` header were **not found** anywhere in
the scanned memory, so the port's admitted exemplar is not the running game's resource either.

**A census self-guard was added**: a scan below a 4 MB floor now publishes `inconclusive` instead of an absence
list, so a failed scan can never enter the record as evidence of absence. (An earlier attempt scanned 0 bytes and
would have reported every needle absent — that defect is fixed, and the recorded run is the one whose scan
actually read 10 MB / 113 MB.)

## Not claimed

No person id was captured at the resolver; no native party appearance resource; no attributable native actor
view comparison; and the instrument still has **no positive end-to-end confirmation at the appearance sites** —
the liveness control validates the plumbing, not the appearance path.

## Cleanup — the full retained checklist, all passed

HKCU restored · both owned processes terminated · no owned orphan · the disposable reset with its baseline hashes
matched and `external_writes` false · the immutable input signatures unchanged for all three roots · the probe's
own INT3 restore verified. The run was **unmonitored** (the Procmon path needs an operator UAC confirmation and
the operator was away), so the external-effects figure is the reset tool's own census.

## Artifacts

`runs/iteration1020-person-id-capture/newgame/` — `run-manifest.json`, `probe-result.json`, the runner console
log and the gate frames. `evidence/product-iteration-1022.json`.
