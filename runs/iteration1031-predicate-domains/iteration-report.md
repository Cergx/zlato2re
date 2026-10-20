# Iteration1031 — RE-C031 r1 (G3, 3/3) — the tail's domains mapped, the gender carrier excluded

**Outcome**: the packaged tail's field domains are mapped, neither d0 nor d6 carries the grammatical gender, and
the `Уникальный` predicate stays **UNKNOWN**. No production code changed; no native runtime launched.

## The domain map (all 1848 `.itm` members)

| dword | domain | reading |
|---|---|---|
| d0 | {0, 1} — 1495/353 | a per-item flag, mixed inside every class |
| d1 | {0} | always zero |
| d2 | 483 values | the **price** (0, 250, 350, 500, 1500, 10000, …) |
| d3 | 74 values | the **weight** in the native 0.1 kg unit (recovered in Iteration1028) |
| d4 | 16 values {0, 32, 36, 40, 42, 44, 46, 50, …} | — |
| d5 | 5 values {0, 10, 15, 17, 20} | plausibly a damage magnitude (sword 15, arrows 20/15, bracelet/money 0) |
| d6 | 15 values {1..15 without 14} | — |
| d7 | 13 values {0, 5, 6, 7, 8, 9, 10, 70, …} | — |

The parts table opens with **gendered** families — keys 0-3 `Уникальный/Уникальная/Уникальное/Уникальные`,
4-7 the cursed forms, 8-11 the two-handed forms, 44-47 the forged forms — so a displayed trait line resolves a
**(family, gender) pair**; the 1019's native line is the masculine `Уникальный` (key 0).

## The gender carrier is excluded (PROVEN, whole corpus)

Every item's localized name was decoded from `sdb\items\lit_names.sdb` (XOR-AA), its head noun classified by
grammatical gender, and cross-tabulated against the tail:

- **d0**: the one-rate is the same in every gender (feminine 61/273, masculine 247/1128, neuter 44/191) ⇒ d0 is
  **not** the gender;
- **d6**: gender-independent (masculine 1:158, 4:151, 5:138, 3:111, 15:108 against feminine 15:51, 1:48, 4:35,
  7:34, neuter 1:50, 15:37, 4:11, 5:11) ⇒ d6 is **not** the gender either.

The 1019 carries d0 = 1, d3 = 1, d5 = 0, d6 = 15, d7 = 0; the 812 money d0 = 0, d3 = 0, d5 = 0, d6 = 1, d7 = 0.

## Why the native discriminator is not obtainable now (PROVEN)

The retained native captures hold exactly **two** item details: the 1019 (d0 = 1, the line present — the positive
control) and the 812 money (d0 = 0, but its tooltip showed only the name `Деньги`, with no description and no weight
line — its detail panel **never rendered**, so it is a **vacuous** control). The fresh hero's inventory resource
`scripts\inventory\hero_items.inv` grants exactly **one** item, `MON_1_0_1` (the money), and the 1019 arrives
through the Kotar farewell route — the hero can own no other `d0 = 0` item on the retained route.

A valid discriminator therefore needs a **bounded grant route** for a non-money `d0 = 0` item, and then a native
session whose detail panel demonstrably renders (the description line present) alongside the rarity line's absence.

## The honest end state

The `Уникальный` predicate stays **UNKNOWN** (the client holds no item part text, so the producer is host-side),
the port keeps **no** rarity line, and its delivered feature remains the bounded 1019 weight line with the
fail-closed source guard. The r1 interval is exhausted (3/3), so the review falls due.

## Artifacts

`evidence/product-iteration-1031.json`.
