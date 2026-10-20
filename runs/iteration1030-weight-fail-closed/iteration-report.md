# Iteration1030 — RE-C031 r1 (G3, 2/3) — the weight source fail-closed, and the next control's trap

**Outcome**: the shipped weight source now behaves like the shipped description on corrupt input, and the next
discriminator's obvious control is proven **vacuous**. Production code changed: `replay/item_catalog.py`,
`replay/input_play.py`, `tests/test_ui_panel.py` and the run-local acceptance helper.

## The hardening

`resolve_item_weight` verifies the exact `items\data\<id>.itm` member bytes of the supported slice against pinned
digests and raises `ItemTemplateError` on a mismatch; a missing pak raises instead of letting an `AttributeError`
escape the Tk callback.

| member | bytes | sha256 |
|---|---|---|
| `items\data\1019.itm` | 131 | `5b36d7723207ffc12f0d5604a59263a74575e69f09e606024a4a60372f7efc43` |
| `items\data\812.itm` | 118 | `d831bb249685653622299c29e2a99acdc6db3453e70fbc5716c2a645dbd1e091` |

⇒ the plan's clause *Missing/ambiguous/corrupt/unsupported input must retain honest unsupported behavior* now holds
for the weight exactly as it already did for the description (which pinned its raw record's digest and raised
`raw record` on a mutation).

**Supersession**: this changes Iteration1028's mutation semantics — a corrupted stat tail used to render
`Вес: 2.1 кг` and now yields **no weight line** (the honest unsupported path). The C030 archives keep the
pre-guard behaviour verbatim; the scale runs re-executed here supersede them for the current code.

| scale | clean_exit | errors | checks |
|---|---|---|---|
| 1 | True | 0 | native line shown; money without a line; corrupt source without a line; restore with it; gameplay state unchanged |
| 2 | True | 0 | same |

Focused suites: 39 tests OK (test_ui_panel, test_inventory, test_kotar_session_checkpoint).

## The next discriminator's control trap (PROVEN)

The obvious `d0 = 0` control — the 812 money — is **vacuous**: its retained native tooltip showed only the name
`Деньги` (no description line, no weight line), so its detail panel **never rendered**. "No `Уникальный` line
there" therefore proves nothing about the predicate.

A valid control must be an **owned, non-money item whose detail panel demonstrably rendered** — the observation has
to record that positive rendering (the description line present) alongside the rarity line's absence. The retained
Iteration987 session's equipment owner was empty, so such an item may need a bounded grant route first; the
packaged corpus gives `d0` for any item id, so the candidate can be chosen freely and then checked against the live
inventory. **Honest fallback**: if no renderable `d0 = 0` item can be owned within a bounded route, `d0` stays
UNKNOWN and the port keeps no rarity line — the money's silent tooltip must not be promoted into a predicate proof.

## The parts table's structure (PROVEN_STATIC)

The table opens with the **gendered** rarity forms — keys 0-3 `Уникальный/Уникальная/Уникальное/Уникальные` and
keys 4-7 the cursed forms — so a displayed rarity line resolves a **(rarity, gender) pair**, not a single flag: the
gender must come from the item itself while the rarity selects the family. The 1019's native line is the masculine
`Уникальный` (key 0), and the `.itm`'s first dword (a per-item 0/1 flag, 1 for 353 of 1848 members, mixed inside
every class) remains an **unproven** candidate for the rarity side only.

## Artifacts

`evidence/product-iteration-1030.json`; the re-executed scale results under
`runs/iteration1028-item-weight-scale{1,2}/ui/`.
