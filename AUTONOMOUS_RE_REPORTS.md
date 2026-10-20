<!-- re-reports {"cycle_id":"RE-C030","revision":1,"review_baseline":1024,"N":4} -->

# Active autonomous RE iteration reports

RE-C030 r1, G3; baseline/review1024; N=4, **0/4 starts**.
NEW outcome: recover item1019's native-backed weight numeric input/unit/format,
integrate through existing current-owner read-only inspection and accept the
actual scale1/2 consumer. No appearance continuation or equipment subsystem.

RE-C029 is **CLOSED PARTIAL**, final r4, iterations1015–1024, **10/10 unique
starts**, final interval1022–1024 exhausted3/3. All ten canonical starts/report
bodies/hashes, including historical overclaims, are archived **verbatim** at
`reviews/archive/RE-C029/iteration-reports.md`; final r4 plan:
`reviews/archive/RE-C029/task-plan-r4.md`; closure:
`reviews/archive/RE-C029/closure.json`. Archives were byte/hash checked before
this genuine-cycle reset. R1–r3 revision archives remain immutable history,
not separate cycle closures.

1015/1020 ledger completed values are recording artifacts read as PARTIAL;
1024 partial matches its resource-family milestone. Review:
`reviews/review-RE-C029-r4.md`. RL_5 still draws the explicit chain-resolved
fail-closed PORT_ONLY Siger stand-in, NOT the controlled actor's native runtime
appearance resource.1016–1024 added no executable behavior. Hero audio/shader/
resource family is recovered, not its visual body/party-spawn producer or
selected-RL_5 native visual association; startup remains unobserved.

Ready transition: `reviews/transitions/RE-C029.json`. Default must verify,
align factual STATE/sole NEXT at1024 and activate, then dispatch ONE fresh
closed-C029 re-results-reporter via @task, verify its unique result and
acknowledge before C030 RE. Inputs:
`reviews/archive/RE-C029/reporter-inputs.json`.
No activation, reporting completion, RE start, runtime launch or STOP change
is claimed here. Pending/ack status remains default-owned.

Append canonical start/report markers below through `tools/re_workflow.py`.

<!-- re-start {"iteration": 1025, "iteration_id": "Iteration1025", "cycle_id": "RE-C030", "started_utc": "2026-10-20T09:18:19.418786+00:00"} -->

<!-- re-report {"iteration": 1025, "iteration_id": "Iteration1025", "cycle_id": "RE-C030", "outcome": "partial", "body_sha256": "9bfd7b78c4d2e89f91c091912e3b0de0488eb6cd86222d3a8420e807dbd0c2a4"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1026, "iteration_id": "Iteration1026", "cycle_id": "RE-C030", "started_utc": "2026-10-20T09:29:21.139060+00:00"} -->

<!-- re-report {"iteration": 1026, "iteration_id": "Iteration1026", "cycle_id": "RE-C030", "outcome": "partial", "body_sha256": "f3b600de541f9f1a568841e991962b24d14525f2f28dbf5182c72cc984c17821"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1027, "iteration_id": "Iteration1027", "cycle_id": "RE-C030", "started_utc": "2026-10-20T09:35:03.850105+00:00"} -->

<!-- re-report {"iteration": 1027, "iteration_id": "Iteration1027", "cycle_id": "RE-C030", "outcome": "partial", "body_sha256": "d2247cc83ac820dcb3b602d1fe1f16f4f202c0b4e1dab93faf784eba419058d1"} -->
# Iteration1027 — RE-C030 r1 (G3, 3/4) — the item's weight is host-owned

**Outcome**: the item's numeric weight is **PROVEN host-owned** and not present in any packaged or saved artefact.
No production code changed, no native runtime launched.

## The packaged census (exhaustive, over text-capable members)

Every pak member with a text-capable extension (`.sdb .scr .inv .prs .cs .age .dat .txt .itm .pad`) was scanned
for the CP1251 weight markers — the byte pair `кг` (ea e3), `%g`, and the word `Вес`:

**Exactly one packaged member carries a weight template** — `sdb\items\itemdescparts.sdb` (1251 B; `Вес`=1,
`кг`=1, `%g`=1; key 41 = `Вес: %g кг`). Every other hit is prose (`dialogsphrases.sdb` Вес=14, `hints.sdb`,
`diary\*`, `randomlitnames.sdb`, `user_interface.sdb` Вес=1, `l33_2.sdb`).

**No packaged member carries a per-item weight VALUE.**

## The panel label is packaged too

`sdb\user_interface.sdb` key 29 = `Вес` — exactly the label read from the native `Вес 0.1/20.1` row.

## Who reads the SDBs

- **`Client.dll`** (1 331 200 B): exactly **six** `.sdb` literals — `sdb\hero.sdb` (0x10df78),
  `sdb\multiplayercampaign\{technical,literary,descriptions}.sdb` (0x111230/0x111258/0x111280),
  `sdb\perks\{perks_desc,perks_lit}.sdb` (0x11607c/0x116098). **No items SDB path, no `itemdesc` substring at all.**
- **`Server.dll`** (589 824 B): no readable strings whatsoever — no `itemdescparts`, no `sdb\items`, no
  `items\data`; its only `%g` sits inside a compressed blob. **It is packed.**

⇒ The client is a thin renderer. The item's description, the parts templates, the panel label **and the numeric
values that fill them** come from the **host**. That answers the plan's open question: not the client, not a
packaged member.

## Candidates excluded by measurement, not by absence

| candidate | verdict |
|---|---|
| `.itm` tail dword 0 (1 for the 1019, 0 for money/sword/arrow/1695) | **refuted as the weight** — a sword of weight 0 is implausible; it is better explained by the tooltip's rarity line (`Уникальный` = parts key 0, shown for the 1019 and not for the money) ⇒ a uniqueness flag |
| the 1019's 76-byte `.itm` tail | three extra dwords + the record's +0x14..+0x54 mirror (verified dword by dword); no float, no weight literal |
| the live record's +0x80 stat list `(926,210),(971,241),(1464,169),(1490,243),(1516,57)` (the money's is empty) | right shape, but no value is 1 (the 0.1 kg unit) or 100 (grams) |
| the saved record's +0xB4 | refuted in Iteration1026 |

## The port verdict

**PROVEN bounded negative**: there is no packaged or saved source for item1019's weight. The port cannot display a
source-derived weight; the packaged part-41 template gives the label and unit, the value is host-owned. The port's
item weight therefore stays **UNSUPPORTED** (the plan's own rule: missing input keeps honest unsupported
behaviour), and hardcoding the retained `0.1` stays refused. The recovered panel producer is not portable either —
the port has no equivalent hero-panel row, so carrying it over would be a new feature, not the requested property.

## The one bounded native observation (specified, not executed)

During the gated slot1 hover (the Iteration987 route), census the client's memory for the **formatted** CP1251
`Вес: 0.1 кг` and separately for the **template** `Вес: %g кг`. A hit on the formatted line with none on the
template makes the host-delivery conclusion PROVEN_RUNTIME and proves the numeric source lies outside every
packaged and saved artefact; the opposite result reopens the client route. The Iteration1022 census machinery and
the Iteration987 gated route already exist, so this needs no new probe infrastructure.

## Artifacts

`evidence/product-iteration-1027.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1028, "iteration_id": "Iteration1028", "cycle_id": "RE-C030", "started_utc": "2026-10-20T14:38:37+05:00"} -->

<!-- re-report {"iteration": 1028, "iteration_id": "Iteration1028", "cycle_id": "RE-C030", "outcome": "completed", "body_sha256": "476c283bb4c5b86713acaa88f2c89c935a923f18dab4a4cdba96deed2e3fc585"} -->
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
<!-- /re-report -->
