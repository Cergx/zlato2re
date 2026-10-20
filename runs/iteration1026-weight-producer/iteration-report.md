# Iteration1026 — RE-C030 r1 (G3, 2/4) — the client's weight producer, and a refutation

**Outcome**: the client's weight producer is recovered (PROVEN_STATIC) and Iteration1025's +0xB4 hypothesis is
**refuted**. No production code changed, no native runtime launched.

## The producer (Ghidra, authoritative `Client.dll`, base 0x12000000)

The hero panel's «Вес» row is built by **`FUN_1201e92c`** with the module's only `%g/%g` literal
(`0x12128c04`), called from the panel renderer `FUN_120661cc` at coordinates `(0x1f1, 0x255)`:

```c
int FUN_1201e92c(void *this, int actor, int *carried_out, int *max_out) {
  if (carried_out) {
    iVar1 = (**(code **)(*(int *)this + 0x3c))(actor);   // actor vtable slot +0x3C
    *carried_out = FUN_12004794((float)iVar1);
  }
  if (max_out) {
    iVar1 = FUN_12020620(this, actor);   // Strength
    iVar2 = FUN_120205b8(this, actor);   // Agility
    iVar3 = FUN_1201fb10(this, actor);   // base
    fVar4 = FUN_1201b1c4((float)(iVar1*0x14 + iVar2*0x14 + iVar3), 0x1e);
    ...
    *max_out = clamp(FUN_12004794((float)local_18), 1, 9999);
  }
}
```

- **carried** = the actor's own virtual **+0x3C** result — the engine's running carried-weight total, *not* a field
  read out of an item record.
- **max** = `20·Str + 20·Agi + base`, then `FUN_1201b1c4(value, 0x1e)` (the actor-modifier layer over the 0x14-byte
  property rows, flags 0x40/0x80/0x100), clamped to [1, 9999].
- `FUN_12004794(float)` = `ROUND(0.5 + x)` — round-half-up float→int.

## The internal unit is 0.1 kg

The native panel shows Strength=5, Agility=5 and «Вес 0.1/20.1» (read directly from the retained screenshots). So
`max = 200 + base` must render as 20.1 ⇒ the scaled numerator is 201 ⇒ **base = 1** and **one unit = 0.1 kg**.
The carried 0.1 kg is therefore **one unit — the bracelet alone, with the money contributing zero**.

## The refutation of +0xB4

The port's own `replay/save_reader.py:load_hero_wallet` framing (0xc0 bytes per item) was read for all ten
authoritative slots:

| slot | 1019 record | 812 record |
|---|---|---|
| 0, 4, 5, 7, 8, 9 | present, +0xB4 = **100** | present, +0xB4 = **100** |
| 1, 2, 3, 6 | — | present, +0xB4 = **100** |

The money's amount varies over 1000 / 3993 / 64846 / 19964 / 10591 / 10995 and the 1019's per-save stat block at
+0x80 varies (slot9 `(416,177),(417,202),(418,195),(419,196),(420,73)` against slot8
`(813,228),(925,218),(926,210),(971,241)`) — while **+0xB4 is 100 everywhere**. It is a template-level constant.
It cannot be the weight: the money has weight **0** (no weight line in its tooltip, and the carry is exactly the
bracelet's one unit) yet also carries 100; and 100 in the 0.1 kg unit would be 10 kg, not 0.1 kg.

`evidence/product-iteration-1025.json` is corrected in place (`correction_after_iteration_1026`); its display
contract, unit, precision, native display and layout offsets stand.

## The port-source answer (bounded negative)

The port **cannot** source item1019's weight from the packaged content it reads: the `.itm` template carries no stat
values and +0xB4 is refuted. The honest end state is **UNSOURCED** — hardcoding the retained `0.1` stays refused.

## Still open

- The item's own weight stat: the live 1019 record's +0x80 block holds five `(id,value)` pairs
  `(926,210),(971,241),(1464,169),(1490,243),(1516,57)` while the money's is empty — the right shape, but no value
  there is 1 (the 0.1 kg unit) or 100 (grams).
- The `.itm` stat block (76..276 bytes over 1848 members, 1741 distinct bodies); its field semantics live in the
  **server's** parser, per the prior art *Server owns stats*.
- The producer of the tooltip's part-41 `%g`: the client holds **no** `кг` and **no** `itemdescparts` path, so the
  host may deliver the already-formatted line — to be settled, not assumed.

## Artifacts

`evidence/product-iteration-1026.json` (and the corrected `evidence/product-iteration-1025.json`).
