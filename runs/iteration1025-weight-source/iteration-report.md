# Iteration1025 — RE-C030 r1 (G3, 1/4) — the weight display contract and the native numeric field

**Outcome**: the display contract is recovered exactly and the native numeric candidate field is located; the
port was deliberately NOT changed (the producer is unproven, and the plan forbids a hardcoded literal).

## The label and the unit are data, not code

`sdb\items\itemdescparts.sdb` (1251 bytes, sha256 pinned in the evidence) is a **plain CP1251** member — NOT
XOR-AA, unlike `descriptions.sdb` and `lit_names.sdb` (applying XOR-AA here yields `yGB@JAVGQC` instead of the
real text). Its exact-closure walk yields 53 records:

| key | record |
|---|---|
| 0 | `Уникальный` |
| 41 | `Вес: %g кг` (raw bytes `c2e5f13a20256720eae32a`) |
| 12–40 | the other stat templates (`Рубящее повреждение: %d - %d`, `Прочность: %d%%`, `Материал: %s`, …) |

A byte scan of the authoritative `Client.dll` (1331200 bytes) for the CP1251 pair `кг` returns **one** hit at
`0x0fb1b2`, whose context is not a format string ⇒ the client formats a numeric value into the packaged template.
**Unit**: kilogram. **Precision**: `%g` (six significant digits, trailing zeros stripped) — 0.1 renders as `0.1`.

## The native display (independent oracle)

Read directly from `runs/iteration987-native-inventory-attempt6/iter987-inventory-item1019-after-hover.png`:

```
Браслет Алдана
Уникальный
Вес: 0.1 кг
```

Line 2 is itemdescparts key 0; line 3 is key 41 rendered with the numeric weight.

## The native numeric field

The retained Iteration987 capture holds the two server-delivered current-owner item records (owner 39):

| record | kind | ref | amount | u32 at +0xB4 |
|---|---|---|---|---|
| money | 18 | 812 | 1000 | **100** |
| bracelet 1019 | 25 | 1019 | 1 | **100** |

Layout now pinned: kind +0x08, flags +0x0C, max_stack +0x34, item reference +0xA8, owner slot +0xAC, amount
+0xB0. 100 rendered as kg at `%g` precision is 0.1 ⇒ **weight_kg = u32_at_0xB4 / 1000.0**. The hero panel in the
same screenshot shows `0.1/20.1` (carried/maximum), consistent with the bracelet alone at 0.1 kg.

## The .itm carries no stat values

`items\data\1019.itm` = 131 bytes; header dwords (tag 4, id 1019, kind 25, flags 40, limit 1); 76-byte tail with
u32s `[1,0,0,1,0,0,15,0,0,0,-1,1,1,1,1,1,1,1,0]` — the `15` aligns with the record's +0x20, so the tail MIRRORS
the record's fixed head instead of carrying values. Across the 1848 `.itm` members the tails vary over 76..276
bytes with 1741 distinct bodies: a real per-item structure, but with no stat values for this item.

## Not proven, and deliberately not integrated

- The weight SEMANTICS of +0xB4 are a **STRONG_INFERENCE**, not a producer fact: both observed items share the
  value 100, so the field is not self-identifying; the client code that reads it and divides it into kilograms is
  **not** recovered.
- The port's own source for the weight is an open question (the packaged `.itm` has no stat values; the server's
  stat table is the candidate).
- Therefore the port was **not** changed, the inspection view still declares weight unsupported, and no scale1/2
  acceptance or wrong-source ablation was run. Hardcoding the retained `0.1` was refused.

## Next

RE-C030 r1, 3 starts remain. Next start: the PRODUCER — recover the client code that reads the record's numeric
field and renders it through itemdescparts key 41, which must confirm the field, the scale and the division, and
settle whether the port can source the value from packaged content at all. Then integrate through the existing
read-only current-owner detail producer/renderer and accept the real consumer at scales 1/2 with a wrong-source
mutation that fails and a restoration that passes.

## Artifacts

`evidence/product-iteration-1025.json`.
