# Iteration1019 — RE-C029 r3 — the bounded native observation, prepared and validated

**Cycle**: RE-C029 revision 3 (G6, N=3 new starts, review baseline 1018) — 1 of 3 r3 new-interval starts consumed.
**Outcome**: research-only milestone. **No production code changed, no native process was launched, nothing was
attached and no code was patched.** The observation is built and statically validated; the bounded gated run is the
next start.

## Why this iteration stopped at preparation

The r2 review selected option (a): a **bounded native observation of exactly one missing value** — the person id
the host engine service returns for the controlled actor's resource key `2249347597` (`0x8612520D`) — followed by
the same native-identity integration and actual scale1/2 consumer acceptance.

A native run in this project is not a single command: it carries the preflight, the disposable reset, the
screenshot gate and its per-run confirmation file, move-then-hold input, the run itself, and a verified cleanup
(INT3 byte restored with a readback assert, `DebugActiveProcessStop`, no owned orphan process, disposable tree
reset, unchanged authoritative input integrity). That is a full milestone in its own right, and it deserves its
own start with a clean preflight rather than being appended to a turn that had already delivered three iterations
and two review cycles. The value of this iteration is that the run is now **mechanical**: the address, the
argument layout, the ASLR status and the positive control are all settled and checked.

## The probe (built, validated, NOT yet executed)

`tools/_native_client_person_id_probe.py` — an INT3 probe at the client's resolver call site.

**The site** — `0x1207F036` (RVA `0x7F036`, file offset `0x7F036` in the disposable client), bytes
`e8 59 e8 ff ff` = `call 0x1207D894`. That is the **only** call site of the appearance resolver, and the id
string it consumes is the host service's output.

**The argument layout at the hit** — exact:

```
0x1207F021  lea  eax, [esp]        ; the id buffer
0x1207F024  push 0x104             ; size
0x1207F02B  push eax              ; buffer
0x1207F02C  push esi              ; the selected candidate
0x1207F02D  call [edx + 0x28]      ; HOST SERVICE -> fills the buffer
0x1207F030  lea  edx, [esp]        ; edx = the buffer
0x1207F033  push edx              ; the id string argument
0x1207F034  mov  ecx, edi
0x1207F036  call 0x1207D894        ; <-- PROBE SITE
```

So on an INT3 hit the id is **already in the buffer**, and the buffer pointer is the top of the stack: one dword
read at `[ESP]` plus one `0x104`-byte read yields the person id. The hit also yields `edi` = the person object,
whose cached candidate index is at `+0x43C` and whose key-table pointer is at `+0x3F4` — the attribution inputs.

**The ASLR check.** `Client.dll`'s `DllCharacteristics` is `0x0000`: `DYNAMIC_BASE` is **clear**, so the client
loads at its preferred base `0x12000000` and a fixed-VA patch is valid — the same convention the retained
`tools/_native_weather_breakpoint_probe.py` already uses against this client. The site is inside `.text`, so the
patch is a legal code patch.

**The positive control.** The probe is **not** self-validating: a hit only means "some actor resolved an id".
The control is the six person ids independently known from the save's `L1_3` `BT_ENTS` chunk — `L0.P741_priest1`,
`L1_2.P382_Weaponary_Leader`, `L1_3.P1_Kotar`, `L0.P744_oficer1`, `L1.P618_Svet_1Zav`,
`L1_2.P134_Svetlograd_Guardian`. A run that reports **none** of them did not exercise the site, whatever else it
produced; only after the control passes can an id outside that set be read as a **candidate** party id.

**Reuse.** The INT3 attach/arm/rearm/readback-restore machinery is the retained, proven pattern of
`tools/_native_weather_breakpoint_probe.py`; the launch/drive/sampling/cleanup chain is the retained
`runs/iteration671-slot1move/slot1move.py` runner (pre-launch input snapshot, host check, disposable reset, DXWnd
launch, owned-process identity verification, client module base/size/SHA verification, cleanup with disposable
reset and input-integrity hashes).

**The gates that still apply.** Screenshot gate reviewed and released through a per-run confirmation file under
the ignored `runs/` tree; move-then-hold input; verified cleanup (INT3 byte restored with a readback assert,
`DebugActiveProcessStop`, no owned orphan process, disposable tree reset, unchanged authoritative input integrity).

## Preflight performed (clean)

* `python tools/check_host.py` → `host check: OK`
* `python -m automation.goldenctl inspect` → no owned runtime process alive (`status: no_match`)
* `runtime/disposable/work/game/GoldenLand.exe` and `runtime/disposable/work/dxwnd/dxwnd.exe` present
* no STOP marker; mode `USER_AWAY_RUNTIME_ALLOWED` (standing authorization)

The probe compiles (`py_compile`) and its constants are asserted by import.

## Not claimed

The controlled actor's person id is **not** observed. No native party appearance resource. No native actor view
comparison. No production or consumer behaviour change. The `wear.pak` lead remains unexamined and unproven, and
the direction→row bucket, the per-frame pacing reading and the feet anchor remain `PORT_ONLY`.

## Verification

No production code changed, so no new observing regression applies: `tests/test_entity_presentation.py`
(17 tests) is unchanged and still passes. The evidence validator reports 1357 files, 0 failures. No native
process was launched, so there was nothing to clean up; the read-only preflight left no state behind and no
scratch directory remains.

## Artifacts

* `tools/_native_client_person_id_probe.py` — the validated probe
* `evidence/product-iteration-1019.json`
* `AUTONOMOUS_RE_STATE.md` — the Iteration1019 bullet and the single Current NEXT
