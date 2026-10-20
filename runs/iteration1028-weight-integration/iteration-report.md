# Iteration1028 — RE-C030 r1 (G3, 4/4) — the weight recovered, integrated, accepted

**Outcome**: the item's weight is recovered from the packaged `.itm`, integrated into the current-owner detail
consumer, and accepted at scales 1/2 with a failing wrong-source mutation and a passing restoration. Production
code changed: `replay/item_catalog.py`, `replay/input_play.py`, `tests/test_ui_panel.py`, `tests/run_all.py`.

## The recovered input

The `.itm` stat tail's **fourth dword** is the item's weight, in the native **0.1 kg** unit. The tail is three
extra dwords followed by the record's +0x14..+0x54 mirror, and the fourth dword equals the record's +0x14 — verified
dword by dword against the live Iteration987 records (the 1019's = 1, the money's = 0).

| item | member | units | kg | rendered |
|---|---|---|---|---|
| 1019 | `items\data\1019.itm` | 1 | 0.1 | **`Вес: 0.1 кг`** — byte-exact with the native tooltip |
| 812 money | `items\data\812.itm` | 0 | 0 | weightless (control) |

## The class census (the implausibility test that the first-dword reading failed)

Over all 1848 `.itm` members the fourth dword has exact class semantics: T_MONEY / T_ARROWS / T_BOLTS / T_AMMO and
the icon-less records **0**; T_BRACELET (100), T_AMULET (96), T_RING (53), T_BOOK (78), T_RECIPE (329), T_POTIONS,
T_FOOD, T_REAGENT **1**; T_MATERIAL **5**; T_STONE 1..3; T_QUEST_ITEM 1..150 (the 1019 = 1); T_HELM 8..29;
T_SWORD 1..50; T_AXE 1..49; T_SPEAR 1..50; T_MACE 15..60; T_CROSIER 15..40; T_ELBARMS 21..58; T_BOW 12..28;
T_CROSSBOW 12..29; T_HANDGUNS 25..35; T_SHIELD 18..50; T_ARMOUR 45..100 — i.e. jewellery 0.1 kg, a helmet 0.8–2.9, a
sword up to 5.0, armour 4.5–10.0, ammunition 0.

## The independent controls

- the native tooltip: `Вес: 0.1 кг`;
- the native carry arithmetic: the panel's `Вес 0.1/20.1` with the producer's own formula gives base = 1 unit, and
  the carried total is 1 (bracelet) + 0 (money) = 1 unit = 0.1 kg — exactly the observed carried value, so the
  money's zero is a measured value;
- the repo's own prior art `STATIC__ITM_RECORD_LAYOUT__TAG4_ID_PATHS_STATS`: a bracelet's fourth dword 1 and a
  quest item's 45 — two more independent samples.

## The integration

- `replay/item_catalog.py`: `resolve_item_weight(items_pak, template_id)` and
  `resolve_item_weight_line(sdb_pak, weight)`; `parse_tag4_item_record` now reports `weight_units` and fails closed
  on a tail under 16 bytes. The parts member is **plain CP1251**, so no XOR-AA is applied.
- `replay/input_play.py`: the current-owner detail view renders the packaged weight line — no literal, no fallback;
  a weightless item shows no weight line.
- `tests/test_ui_panel.py`: the focused observing test (18 pass); the `test_ui_panel` floor was raised 14 → 18.

## The consumer acceptance (real production Tk, scales 1 and 2)

| scale | result | clean_exit | errors | checks |
|---|---|---|---|---|
| 1 | `runs/iteration1028-item-weight-scale1/ui/smoke-result.json` | True | 0 | 2 |
| 2 | `runs/iteration1028-item-weight-scale2/ui/smoke-result.json` | True | 0 | 2 |

The checks: the 1019 shows `Вес: 0.1 кг` and the 812 shows no weight line; a wrong weight **source** (the same
packaged reader over a corrupted `items\data\1019.itm` stat tail) removes the native line and shows `Вес: 2.1 кг`;
restoring the production input recovers `Вес: 0.1 кг`; the gameplay signature never changes and the view is left
as the flow found it. The same consumer was run **without** the weight checks as the control for the harness
plumbing: it also exits cleanly.

Harness: `runs/iteration1028-item-weight/ui_smoke.py` patches the established Iteration959 current-owner consumer
smoke (the Iteration988 detail chain can no longer patch it — its needle no longer matches that source, and the
port's `render_current_owner_records` gained an `sdb_pak=` keyword).

## Corrections in place

- **Iteration1027**: "no packaged member carries a per-item weight VALUE" is **WITHDRAWN** — a false negative of a
  text-marker-only census; and the first-dword rarity claim is withdrawn as unresolved.
- **Iteration1026**: "the `.itm` carries no stat values / the port cannot source the weight" is **WITHDRAWN**.
- **Iteration1025**: now carries the recovered input.

## Residual limits

The zero-unit suppression rule is a PORT_ONLY choice (the native money tooltip shows no weight line, but its detail
panel did not render in the retained capture); only the bounded supported slice renders the weight line; the
tail's other fields stay opaque and the first dword is unresolved; the Iteration1026 panel producer is not itself
integrated (the port has no equivalent hero-panel row).

## Artifacts

`evidence/product-iteration-1028.json` (and the corrected 1025/1026/1027 records).
