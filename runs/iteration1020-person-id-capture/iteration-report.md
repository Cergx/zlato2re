# Iteration1020 — RE-C029 r3 — the bounded native observation, executed

**Cycle**: RE-C029 revision 3 (G6, N=3 new starts, review baseline 1018) — 2 of 3 r3 new-interval starts consumed.
**Outcome**: the prepared observation was EXECUTED. The result is a **PROVEN_RUNTIME NEGATIVE for the controlled
actor**: the client's person-appearance resolver was never executed in the session, while the drive and the
instrument are both positively controlled. No production code changed.

## What was run

`runs/iteration1020-person-id-capture/run_capture.py` (run-local; it CALLS the project's existing helpers and
edits nothing in `automation/`) launched the disposable slot1 RL_5 game and ran
`tools/_native_client_person_id_probe.py --drive-slot1`, which attaches, arms the client's resolver entry
`0x1207D894` (the MUST-FIRE control) and the id call site `0x1207F036`, drives the retained slot1 load flow and
captures the person ids.

## The positive controls (all pass)

| control | result |
|---|---|
| main-menu renderability gate | passed |
| slot1 **selection** gate | passed — `row0_mean 131.36`, `row1_mean 142.63`, `slot1_highlighted true` |
| the load | activated; the post-load frames show the RL_5 world, the party and the HUD |
| the walk phase | the party moved (figures and minimap marker shifted) |
| client module identity | passed like for like — module row base `0x12000000`, module row `image_size 1441792` (the PE `SizeOfImage`, **not** the on-disk 1331200), module row `file_sha256 fbf213b4…` |
| the probe's own pre-patch module read | `base_matches true`; the runtime targets were computed from the module's **actual** base |
| the INT3 arming | the byte read back as `0xCC` at both sites |
| the debug session | live — 5 CREATE_THREAD, 4 CREATE_PROCESS, 6 LOAD_DLL, 3 UNLOAD_DLL |

## The negative

The probe received **zero exception events of any kind** — the debug event counts were `{2:5, 4:4, 6:6, 7:3}` with
**no code 1 at all**, and the exception-code counter is empty. An armed INT3 that is executed always produces an
exception event, so **neither** the resolver entry `0x1207D894` (the MUST-FIRE control) **nor** the id call site
`0x1207F036` was executed in the session.

**Scope**: the loaded slot1 RL_5 outdoor area, with the party standing and then walking through it. The only
actors present are the two **party** figures (matching the two HUD portraits). The level's `persons.pak`-backed
persons — the six `L1_3` `BT_ENTS` persons: the priest, Kotar, the officer, Svetlograd's men — live in other
cells and were never in range, so the control ids could not be produced.

**What this is not**: it is not a claim that the site is wrong or the instrument blind. The drive, module, arming
and debug-session controls all pass, and a non-executed INT3 is reported as *zero exception events* rather than as
*zero hits at the site*. It is a property of the **actor set** in the loaded area, and it is scoped to that.

## Why it matters

The controlled party actor's appearance is **not** produced through the `persons.pak` person chain. That chain
serves the **level-person** path, and the party is not in it. This is the first **runtime** observation on the
**controlled actor itself** — the retained "engine-built party body" note was a different character in a
different scene, compared *by description* — so it corroborates the r2/r3 finding with runtime evidence on the
actor the cycle is about. It also means the controlled actor's person id **cannot** be recovered through this
chain: the actor is not in it.

## Not claimed

The controlled actor's person id is not recovered. The six known ids were not observed, so the instrument has no
**positive** end-to-end confirmation yet — only the drive, module, arming and debug-session controls. No native
party appearance resource, no attributable native actor view comparison, no production or consumer change.

## The eight attempts, honestly

Each failure was a **harness defect, not a native negative**, and each was fixed against the retained proven
probe `tools/_native_door_registration_probe.py`:

1. `inspect()` called without its exe argument;
2. the client module row read before the DLL was mapped (the project's own `_validate_client` waits for it);
3. the probe's drive missing the repo root on `sys.path`;
4. the debuggee's startup events left uncontinued — the game stayed **suspended** and its window never rendered;
5. the WOW64 exception spellings: the INT3 arrives as `0x4000001F`, not only `0x80000003`;
6. the 64-bit `ExceptionAddress`, whose low 32 bits are the WOW64 target's address;
7. the identity gate comparing the module row's `image_size` against the on-disk file size;
8. the expectation key renamed while the gate still read the old one.

Every attempt's cleanup was verified clean before the next.

## Cleanup (the full retained checklist, all passed)

HKCU restored (no errors) · both owned processes terminated · no owned orphan process · the disposable reset with
its baseline hashes matched and `external_writes` false · the immutable input signatures unchanged for
`authoritative_zlato2`, `authoritative_dxwnd` and `legacy_zlato2` · host check OK.

## Artifacts

`runs/iteration1020-person-id-capture/` — `run-manifest.json`, `probe-result.json`, `runner-console.log` and the
gate frames under `screenshots/` (main-menu, load-menu, slot1-selected, post-load 5/15/30 s, walk 0..2).
`evidence/product-iteration-1020.json`.
