# Iteration1029 — RE-C031 r1 (G3, 1/3) — the `Уникальный` predicate, narrowed not proven

**Outcome**: the predicate is narrowed but **not proven**, and the client turns out to hold **no item part text at
all**. No production code changed; no native runtime launched.

## The d0 class census (all 1848 `.itm` members)

The stat tail's **first** dword is a per-**item** 0/1 flag, not a class-level one: 353 members carry 1, 1495 carry
0, and the split is **mixed inside the classes**:

| class | d0 = 0 / d0 = 1 |
|---|---|
| T_AMULET | 2 / 94 |
| T_SWORD | 21 / 87 |
| T_BRACELET | 10 / 90 |
| T_QUEST_ITEM | 32 / 109 |
| T_AXE | 18 / 56 |
| T_BOOK | 36 / 42 |
| T_RING | 13 / 40 |
| T_POTIONS | 0 / 44 |
| T_MACE / T_RECIPE / T_MATERIAL | 0 / 102, 329, 15 |
| T_MONEY / T_ARROWS / T_BOLTS / T_AMMO | 0 |
| (icon-less) | 0 / 251 |

The 1019 (a `T_QUEST_ITEM`) carries 1; the money, the sword and the arrows carry 0. The second dword (the price)
and d0 are independent fields (326 of the 353 `d0 = 1` members carry a nonzero price, 27 do not).

⇒ The Iteration1027 claim that d0 is "the uniqueness flag" **stays withdrawn**: the census neither confirms nor
refutes it, because a per-item uniqueness flag would legitimately be mixed inside a class.

## The client holds no item part text

A byte scan of the authoritative `Client.dll` (1 331 200 bytes) returns **zero** hits for every item part text:
`Уникальный` 0, `Проклятый` 0, `Не опознано` 0, `Материал: ` 0, `Вес: ` 0. With no `кг` in a format-string
context, no `sdb\items` path, no `itemdesc` substring and only six `.sdb` literals in the whole module, the client
**never composes the item's part lines** — the host reads the parts table and hands over finished lines.

⇒ **The predicate that selects the `Уникальный` line is host-side.** It is not in the client binary, and the
authoritative `Server.dll` is packed (no readable strings), so the predicate's producer is **not statically
recoverable in this cycle**.

## The port's honest state

The only packaged candidate is d0 (1 for the 1019). Rendering a packaged `Уникальный` line on that basis would be a
guess, so the port keeps its bounded 1019 detail — with the packaged weight line — and **no** rarity line. No port
change is justified before the predicate is proven.

## The discrimination (specified, not executed)

One native item detail whose **packaged d0 is 0** and which shows **no** `Уникальный` line, against the 1019's
`d0 = 1` with the line, settles it: d0 is the predicate ⇒ the line can be integrated into the same read-only
consumer with the scale1/2 mutation/restoration acceptance; or the line is host-composed ⇒ the port leaves it out.

## Artifacts

`evidence/product-iteration-1029.json`.
