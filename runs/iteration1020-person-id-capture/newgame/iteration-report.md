# Iteration1021 — RE-C029 r3 — the instrument validated, and the person chain observed not to run

**Cycle**: RE-C029 revision 3 (G6, N=3 new starts, review baseline 1018) — **3 of 3 r3 new-interval starts
consumed**; the r3 review falls due at the end of this interval.
**Outcome**: a decisive capture. No production code changed.

## The method was changed first

The slot1 route was replaced by the **retained PROVEN_RUNTIME new-game flow**
(`evidence/native-gameplay-reached-20261003.json`): `DRAG@768:147` (the "Играть" entry) → the character
creation screen → `DRAG@847:724` (the confirm check-mark) → **gameplay**.

The captured frame (`screenshots/gameplay-20s.png`) is the **l1_3 upper-floor library room** — stone walls,
bookshelves, benches, a rug, a hanging lamp, the HUD with the party portrait and the 21:21 clock, the open
dialogue *"Верховий Хрен Когар: Доброе утро, Вертас. Слушай меня внимательно"* — and **three visible figures**
(the party member in the blue/white striped top, a grey figure, a red/white figure). The level's
`persons.pak`-backed persons are therefore on screen in this session.

## The instrument is validated

A **MUST-FIRE liveness control** was armed alongside the appearance sites: `0x1202E1FC` — the site the prior art
*proved* fires in a gameplay scene with "character, NPCs, doors and HUD present" against this very client
(`evidence/native-client-2e1fc-validated-20260923.json`: status SUCCESS, HIT ordinal 5, `handler_va
0x1202E1FC`).

It fired **3277 times**, with the WOW64 breakpoint code `0x4000001F` (3277) and its single-step rearm
`0x4000001E` (3276) both present, the address selected from the 64-bit `ExceptionAddress`'s low 32 bits, the
registers read, and the INT3 restored with a readback assert.

**The exception plumbing works.** The earlier zero-exception-event readings were a plumbing artefact of the
un-armed control, not a property of the code path.

## The finding

With the instrument validated, the two appearance sites fired **zero times**: the client's person-appearance
resolver `0x1207D894` (the MUST-FIRE control for the appearance path) and the id call site `0x1207F036` were
**not executed** in a session that reached the l1_3 library room with NPCs on screen.

So the chain the C027/C029 binding is built on —

```
person id -> scripts\persons\<id>.scr -> res_name -> persons\<res>\<res>.pad + animation sheets
```

— is **not** the runtime appearance path for the observed actors. The controlled actor's appearance arrives by
some other route.

**This corrects Iteration1020**, whose zero rested on an unexercised exception path: the negative is a property
of the code path, not of the plumbing. It weakens — without formally excluding — the chain the port's binding is
built on.

**Remaining caveat**: the probe attaches after the client module is mapped, so a resolution in the client's own
**startup** is outside the armed window, and a startup preload reused by the level load would explain the zero.
The new-game *load* itself was armed, so a load-time resolution is excluded; covering the startup window needs
the launch-under-debugger variant.

## Two harness defects found and fixed on the way

1. The drive worker was started only for `--drive-slot1`, so the first new-game run had **no worker** and an
   empty drive result. The corrected runner status derivation reported it as `DRIVE_NOT_REACHED` rather than as a
   completed milestone — the derivation fix earned its keep.
2. The renderability gate saved **no frame** on failure, so a failed gate was undiagnosable. It now saves every
   poll's frame and the last polls' stats.

## Not claimed

No person id was obtained; the six known control ids were never seen at the resolver; no native party appearance
resource and no attributable native actor view comparison.

## Cleanup — the full retained checklist, all passed

HKCU restored · both owned processes terminated · no owned orphan · the disposable reset with its baseline hashes
matched and `external_writes` false · the immutable input signatures unchanged for all three roots · the probe's
own INT3 restore verified with a readback assert. The run was **unmonitored** (the Procmon path needs an operator
UAC confirmation and the operator was away), so the external-effects figure is the reset tool's own census.

## Artifacts

`runs/iteration1020-person-id-capture/newgame/` — `run-manifest.json`, `probe-result.json`, the runner console
log and the gate frames. `evidence/product-iteration-1021.json`.
