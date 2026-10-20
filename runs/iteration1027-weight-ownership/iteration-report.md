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
