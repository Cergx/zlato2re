<!-- re-reports {"cycle_id":"RE-C031","revision":3,"review_baseline":1034,"N":4} -->

# Active autonomous RE iteration reports

RE-C031 remains OPEN, r3, G3; original baseline1028, review baseline1034;
N=4 NEW starts, **4/4** consumed. Reviewed r1 and r2 each exhausted **3/3**.
All ten unique starts **1029–1038** remain consumed (**10/10 hard cap**). No
iteration11; mandatory review is due before further RE. No cycle rename, report
reset or reporter.

Same outcome: recover the ACTUAL selecting input/producer of native `Уникальный`,
integrate through earned1019 current-owner read-only inspection and accept real
scales1/2 wrong-source/restoration. Iteration1035 proved d3=weight by visible
source consumption. Iteration1036's d5=15 experiment is inconclusive: its inherited
Kotar 0x31B4 gate was mis-correlated, and the safe retry stopped before input.
Iteration1037 connected GoldenLand.exe's itemdescparts SDB load to a registry slot.
Iteration1038 bounded the startup call path but still did not reach a detail
consumer. No selector or rarity result is established. The interval review must
decide honest closure/reselection or a protocol-authorized approach revision;
preserve every start and acceptance criterion. No successor has been activated.

Delivered1030 weight guard stays fail-closed for digest-pinned1019/812:
corruption/missing pack NO weight line, pristine0.1kg, existing scales1/2 accepted.
This supersedes1028's old corrupt2.1kg behavior, not C030 archives. Zero suppression
PORT_ONLY; per-item weight-line producer unrecovered. No rarity/grant/equip/combat/
admission behavior was added. Money remains a vacuous native negative.

Review: `reviews/review-RE-C031-r2.md`, PARTIAL / revise_approach.
Final r2/pre-edit reports archived VERBATIM at `reviews/archive/RE-C031/`;
`revision2-closure.json` says cycle_closed:false. Prior r1 receipt/archives intact.
Ready revision receipt: `reviews/transitions/RE-C031-r2-to-r3.json`.
Use verify-revision/revise (assigned application), NOT verify-transition/activate.
Default aligns factual STATE/sole NEXT before RE. No closed-cycle reporter.
Stable LOOP and C029/C030 closures/limits stay unchanged. All canonical entries
below remain VERBATIM, including historical claims qualified by the r1/r2 reviews.

Append canonical start/report markers below through `tools/re_workflow.py`.

<!-- re-start {"iteration": 1029, "iteration_id": "Iteration1029", "cycle_id": "RE-C031", "started_utc": "2026-10-20T10:09:12.474090+00:00"} -->

<!-- re-report {"iteration": 1029, "iteration_id": "Iteration1029", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "77f08aed9b04dc825249a9c42ddbb353c6f771eb8cd414ba8b41b76175091700"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1030, "iteration_id": "Iteration1030", "cycle_id": "RE-C031", "started_utc": "2026-10-20T10:13:31.566394+00:00"} -->

<!-- re-report {"iteration": 1030, "iteration_id": "Iteration1030", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "b2f0d7c9dfd84511fa7ea3f2a16fe6b39c9e7d2d43be21fa7589cf26bdbdb254"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1031, "iteration_id": "Iteration1031", "cycle_id": "RE-C031", "started_utc": "2026-10-20T10:22:48.168526+00:00"} -->

<!-- re-report {"iteration": 1031, "iteration_id": "Iteration1031", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "881e181e91f9db4aba210236f60425d55dc3541985e8e285e9ab8eef420ec4b7"} -->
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
<!-- /re-report -->

<!-- re-start {"iteration": 1032, "iteration_id": "Iteration1032", "cycle_id": "RE-C031", "started_utc": "2026-10-20T10:32:08.867454+00:00"} -->

<!-- re-report {"iteration": 1032, "iteration_id": "Iteration1032", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "05b3633474a01ac2377d15b2068cea43dc75f2dab367a23697203d08599b3c30"} -->
# Iteration1032 — RE-C031 r2 (G3, 1/3) — the reversible source intervention, built and verified

**Outcome**: the intervention that can prove the predicate **causally** is built and mechanically verified, and the
disposable tree is left pristine. No production code changed; no native session launched.

## Why a repack

The pak's members are zlib-compressed (`codec 1`), and the stored members (`codec 0`) carry their payload directly
after the codec word — so an in-place byte patch of a member is impossible. The repack copies every member's
**compressed stream verbatim** and recompresses only the patched member, rewriting the index's offsets: no member is
re-encoded, so nothing else can drift.

## The verified results

| check | result |
|---|---|
| the disposable pak is clean | all **3786** members decompress to bytes identical to the authoritative `Data/items.pak`'s (0 differences) |
| the repack is faithful | every member of the repacked pak decompresses to the original bytes **except** the patched one, whose `d0 = 0` while its `d3` (the weight) = **1** is untouched; 4 044 707 bytes vs the original 4 044 708 |
| the disposable pak is untouched | digest still `37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0` |
| the swap procedure | copy the pristine pak aside → copy the repack over `runtime/disposable/work/game/Data/items.pak` → run the gated session → restore the pristine bytes and verify the digest |

## The intervention itself

The predicate's producer is **host-side** (Iteration1029), so the discriminating test is an isolated, effective,
reversible change of the packaged source the host reads: the 1019's `.itm` stat tail's first dword (the d0
candidate) flipped 1 → 0. If the native tooltip's `Уникальный` line **disappears** under the intervention and
**returns** when the pristine pak is restored, the predicate is proven causally — not merely associated. A second
d0 = 0 item without the label would supply association only.

## Disclosure: a corruption and its restoration

This iteration's **first attempt** patched a member's raw bytes in place inside the disposable pak and then aborted
on its read-back, leaving that member **corrupted**. The defect was detected immediately, the pristine copy the
attempt had taken was restored, and the digest chain is now proven end to end:

- the disposable pak is back to `37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0`;
- the 1019 member reads again as 131 bytes, sha256 `5b36d7723207ffc12f0d5604a59263a74575e69f09e606024a4a60372f7efc43`;
- all 3786 members match the authoritative pak byte for byte.

**No authoritative file was written** — the authoritative pak was only *read* for that comparison.

## The remaining dependency

The intervention's effect can only be observed in a live native session, which needs the existing gated machinery
(the Iteration987 slot1 route with its per-run confirmation files). The 1019's tooltip under the pristine pak is the
positive control. The predicate stays **UNKNOWN** and the port keeps **no** rarity line.

## Artifacts

`evidence/product-iteration-1032.json`; the verified repack is a scratch artefact under `.tmp/` (not a durable
record).
<!-- /re-report -->

<!-- re-start {"iteration": 1033, "iteration_id": "Iteration1033", "cycle_id": "RE-C031", "started_utc": "2026-10-20T10:37:24.551720+00:00"} -->

<!-- re-report {"iteration": 1033, "iteration_id": "Iteration1033", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "c507fc4fb61502197eb459ffcc8244d92a6a00db8446f1cd2119a1f3b9462fc4"} -->
# Iteration1033 — RE-C031 r2 (G3, 2/3) — the mechanism is proven, the observation is not

**Outcome**: the intervention's **game-side fidelity is proven** (the game loads the repacked pak and the ordinary
route runs with it), but the harness's own baseline check rejects the base-tree route and the in-flow injection did
not fire at runtime. **No observation was made, no gate was confirmed, and the predicate stays UNKNOWN.** No
production code changed.

## What is proven

**The game loads the repacked pak.** In the base-tree attempt the harness's `reset()` installed the verified repack
into the disposable work tree and the game started and ran the ordinary Kotar route with it: the work tree's pak
digest read **while the game was running** was the repack's
`10d7b95c54055084e01c9b3922d30f4e074918a3d63076b51c0baa618513030c`, and the HUD, the dialogue and the route all
worked ⇒ the repack's **format fidelity against the game's own reader is established**, and the possible tooling
negative (the game refusing the repack) did **not** occur.

**The harness refuses a modified baseline.** The same attempt failed with `RuntimeError: reset baseline verification
failed` — the harness verifies the work tree against `runtime/disposable/baseline.json` ⇒ the swap must happen
*inside* the flow, after the reset.

**The in-flow injection did not fire.** It was written into a run-local copy of the established observer
(`runs/iteration1033-d0-intervention/observer_1033.py` — the 987 artifact stayed untouched), patching the harness
template's launcher line. The mechanical chain check passed (the observer text compiles, the patched template
compiles, the swap call precedes the launcher line, the launcher line stays intact) but at **runtime** no marker file
was written and the work tree's pak stayed pristine while the game ran ⇒ the swap never executed.

## What was deliberately NOT done

The run was stopped with the tree pristine. **No confirmation gate was written, no tooltip was read under an
un-intervened pak, and no false negative about `d0` was recorded.** The retained 987 baseline remains the only
observation of the `Уникальный` line.

## The digest chain

pristine `37bf69c8…` → (base-tree attempt) repack in the base tree, repack in the work tree at launch `10d7b95c…` →
**both trees restored byte-exactly** to `37bf69c8…`, the game and DXWnd stopped, no stray backup in either Data
directory, and the authoritative `Data/items.pak` only ever **read**.

## The remaining plumbing (one start left: 1034)

Install the swap in the flow between the harness `reset()` and the launcher `Popen`, write a marker file with the
digests, and **require that marker to exist before writing any confirmation** — a run without the marker is void and
must not produce a tooltip reading. Then drive the ordinary Iteration987 gate chain and at the 1019 hover read the
tooltip against the retained baseline: the `Уникальный` row must **vanish** while `Вес: 0.1 кг` (d3 untouched) and
the description stay (proving `d0` causally); an unchanged tooltip **refutes** `d0`; a broader change is an
unexplained effect. The 812 money hover stays the vacuous control.

## Artifacts

`evidence/product-iteration-1033.json`; the run-local tooling under `runs/iteration1033-d0-intervention/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1034, "iteration_id": "Iteration1034", "cycle_id": "RE-C031", "started_utc": "2026-10-20T11:23:41.608802+00:00"} -->

<!-- re-report {"iteration": 1034, "iteration_id": "Iteration1034", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "8dc0a400ceb83389210240cab3e928b5bea1874d77e27dbc7d9bb9af794bbb02"} -->
# Iteration1034 — RE-C031 r2 (G3, 3/3, last start) — NEGATIVE RESULT: d0 is not the rarity selector

**Outcome**: the intervention ran with a proven at-launch marker, the whole ordinary gated route completed on the
intervened pak, and the native 1019 tooltip came back **pixel-identical to the retained pristine baseline** — the
`Уникальный` line and `Вес: 0.1 кг` both persist. **The `.itm` stat tail's first dword is NOT the selector of the
rarity row.** No production code changed; the port keeps no rarity line.

## The intervention ran, provably, at launch

The swap hook fires immediately before the launcher's `Popen` and writes a marker file with the digests read at
that instant (`runs/iteration1033-d0-intervention-attempt2/INTERVENTION-SWAPPED.txt`):

```
pristine_sha256_before_swap=37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0
patched_sha256_at_launch=10d7b95c54055084e01c9b3922d30f4e074918a3d63076b51c0baa618513030c
member=items\data\1019.itm   tail_first_dword=1->0   weight_dword=1 (untouched)
```

## Iteration1033's root cause (worth keeping)

The in-flow injection was a **silent no-op** because the harness template is **imported as a module**
(`from tools import _native_menu_input as menu` in the Iteration885 observer) — patching its source *text* could
never reach the launcher — and the BASE script's own template is
`runs/iteration984-kotar-early-farewell/run_native_route6.py`, not `tools/_native_menu_input.py`. The working hook
replaces the **imported module's `subprocess` reference** with a proxy whose `Popen` installs the repack before the
dxwnd launch; the module has exactly one `Popen` (the launcher at `tools/_native_menu_input.py:377`, inside
`main()`, after the harness `reset()` at line 367) — the same attribute-patching mechanism the 885 observer already
uses for `menu.focus` and `menu._move_and_click`.

## The observation

Six gates, each confirmed from the actual screenshots: Kotar stage2 (0x31B4), early (0x3AAD) and terminal (0x3583)
dialogues, the HUD gate, the open-inventory gate and the 812 money control hover (`Деньги`, name only — matching the
baseline). Then the 1019 was hovered read-only at the baseline's own client point **228:729**; the run's
`item-observation.json` status is **COMPLETED**.

| region | intervened vs retained pristine baseline |
|---|---|
| tooltip (10,470)–(475,685) | **identical**, max delta **0** |
| panel weight row (280,590)–(520,615) | **identical**, max delta **0** |
| 1019 slot icon (205,705)–(255,755) | 230 px differ (>8), max delta 49, confined to the icon's **right arc** |

A mirror/flip hypothesis for the icon difference is **mechanically refuted**: `a` vs `mirror(b)` differs in 1512 px,
far worse than `a` vs `b` = 229.

## The claim, and its bound

**The tail's first dword does not select the `Уникальный` row.** The claim is conditional on the game having read
the patched member: the file state at launch is proven by the marker and the icon rendering demonstrably changed
under the patch, but a **single** pristine capture cannot exclude an animation-phase alternative for the icon
difference. The next start must supply a **visible positive control** — a patch whose change must appear on screen
(e.g. the weight d3 1→10, which must render as `Вес: 1 кг`).

What it buys: **d0 is eliminated** from the candidate set for the rarity predicate. The carrier of the
`Уникальный` line remains unidentified (the client holds no item part text; the host composes those lines), so the
port keeps no rarity line.

## Hygiene

Both disposable trees restored byte-exactly to `37bf69c8…` (work and base verified), the game and DXWnd stopped, the
authoritative `Data/items.pak` only ever **read**.

## Artifacts

`evidence/product-iteration-1034.json`; `runs/iteration1033-d0-intervention-attempt2/` (the marker, the six gate
screenshots, the comparison images, the run's observation); `runs/iteration1033-d0-intervention/{observer_1033.py,
launch2.py}`.
<!-- /re-report -->

<!-- re-start {"iteration": 1035, "iteration_id": "Iteration1035", "cycle_id": "RE-C031", "started_utc": "2026-10-20T11:54:28.791335+00:00"} -->

<!-- re-report {"iteration": 1035, "iteration_id": "Iteration1035", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "9431c69ac385b74600395af1877798f12b0df61de76ef36e08dfa489557e861a"} -->
# Iteration1035 — RE-C031 r3 (G3, 1/4) — visible d3 read-control succeeds; rarity remains unknown

**Outcome: partial.** The reversible 1019 d3-only intervention visibly changed the native item weight from `Вес: 0.1 кг` to `Вес: 1 кг`, proving the game consumed the patched member and confirming d3 as weight. No production code changed; the rarity carrier/host producer remains unidentified, and the port still omits the rarity line.

The no-patch rebuild reproduced the original 4,044,708-byte pak exactly (SHA256 `37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0`). The isolated repack changes only `items\data\1019.itm` tail d3 from 1 to 10, leaves d0=1, and has SHA256 `d4ab418ddbab96c5847da86b512d712472af05eda90fe6ca792e97c775fff61e`. The at-launch marker records this expected patched digest. Attempt2 completed all six screenshot gates; the read-only hover at client point 228:729 shows the native tooltip `Браслет Алдана / Уникальный / Вес: 1 кг`. The current-owner snapshot independently records item reference 1019, amount 1, in owner key 39. The same tooltip band's side-by-side visual capture preserves `Уникальный` and changes only the weight text; the 1019 icon crop is pixel-identical to pristine. A guessed fixed rarity box used during exploration overlapped adjacent changed weight glyphs, so its 28-pixel difference is not treated as a rarity change.

Attempt1 timed out on a stale gate filename and is recorded only as a tooling failure. Attempt2 used exact atomic confirmation and completed. Both disposable trees were restored to pristine SHA256 `37bf69c8…`; PowerShell process enumeration returned no game/DXWnd process. Authoritative pak remained read-only.

No executable port behavior was added. Next: targeted d4–d7 or host read/branch-to-line discrimination using this proven read-control; do not implement rarity until its selector/producer is proven. Evidence: `evidence/product-iteration-1035.json`. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1036, "iteration_id": "Iteration1036", "cycle_id": "RE-C031", "started_utc": "2026-10-20T13:10:59.271996+00:00"} -->

<!-- re-report {"iteration": 1036, "iteration_id": "Iteration1036", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "14a6df142cd442bf06f6a4aa5b4883a07ebbdc7ecbb619b6247f9624aa32fbd2"} -->
# Iteration1036 — RE-C031 r3 (G3, 2/4) — d5 discriminator blocked by stale route gate

**Outcome: partial.** A lossless, isolated 1019 d5=0→15 repack was verified; 1078 proves 15 is an existing value in the same packaged T_QUEST_ITEM class. No rarity effect was observed and no production code changed.

Attempt1 installed the repack at launch but an incorrect stage2 screenshot confirmation released one ordinary click; the observer stopped at its next gate with `state=False`. Attempt2 inspected the exact screenshot and sampled dialogue values: its named stage2 gate expected 0x31B4, but `LastPhrase=0x31A7`, `LastAnswer=0x31AD`, and the visible screen lacked the expected reply choices. The gate was atomically aborted before input. This identifies a stale/mis-correlated inherited route gate, not a d5 negative.

Both disposable `items.pak` files were restored to pristine SHA256 `37bf69c8…`; no game/DXWnd/OpenCode process remained, and the STOP marker was absent. The port still omits `Уникальный`. Next: targeted host read/branch-to-line analysis anchored to 1019; do not repeat this gated route before correcting its state/screenshot correlation. Evidence: `evidence/product-iteration-1036.json`. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1037, "iteration_id": "Iteration1037", "cycle_id": "RE-C031", "started_utc": "2026-10-20T13:30:03.192245+00:00"} -->

<!-- re-report {"iteration": 1037, "iteration_id": "Iteration1037", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "01a3003c7d222894608c7cb7a90f0ab0107afce2e9557f00be548e58d0ec49eb"} -->
# Iteration1037 — RE-C031 r3 (G3, 3/4) — host item-parts registration recovered; selector remains open

**Outcome: partial.** Targeted read-only Ghidra queries in the existing `host_action_full` project confirmed that `GoldenLand.exe` loads `sdb\items\itemdescparts.sdb` through `FUN_00408a00`; `FUN_0042c350` copies its handle from `0x0046c310` to registry slot `0x0046c270` (`0x0046c200 + 0x70`). Its direct callers place this in initialization. This is registration, not the item-detail consumer: no branch links live 1019's composition to key 0 or a rarity selector. Direct-reference limits do not exclude indirect consumers.

All read-only project-copy queries passed positive-control, content-hash and cleanup checks. `DispatchDump.java` returned blank C for two functions; instruction/ref outputs supplied the bounded registration evidence, and the first blank-decompile behavior was reported. No runtime or production code changed. The d5 result remains unknown; the port still omits `Уникальный`.

Next: Iteration1038, one bounded path from the registry initializer into an actual detail consumer, or repair the Kotar gate only if visible text and sampled dialogue state can be congruent before input. Avoid repeat generic loader queries. Mandatory review follows Iteration1038. Evidence: `evidence/product-iteration-1037.json`. Usage/time: unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 1038, "iteration_id": "Iteration1038", "cycle_id": "RE-C031", "started_utc": "2026-10-20T13:41:08.817128+00:00"} -->

<!-- re-report {"iteration": 1038, "iteration_id": "Iteration1038", "cycle_id": "RE-C031", "outcome": "partial", "body_sha256": "4ba0ac87bd72508b0ebe15606a8d3f35e0fe69aab53c92b50a1d8c7fa65fdc57"} -->
# Iteration1038 — RE-C031 r3 (G3, 4/4) — initializer boundary, consumer unresolved

**Outcome: partial.** Two bounded read-only `host_action_full` queries followed the recovered SDB registry path. `FUN_0042dce8` is called directly from `FUN_00437b9e` (`entry`). The registry routine `FUN_0042c624` calls `FUN_0042c350`, but its `DispatchDump.java` output again had an empty C section; its string-reference list did not identify a detail consumer. These results support startup/registration context only. They do not prove a table read, queried key, or absence of indirect consumers.

Both project-copy runs passed positive-control, source-hash and cleanup checks. No runtime or input launched; no production changes. Native rarity selector, item1019-to-parts-key flow, and the d5 effect remain unknown; `Уникальный` stays unsupported.

Review is due at the end of this interval and the hard cap: all 10 starts are consumed. Product evidence: `evidence/product-iteration-1038.json`. Usage/time: unavailable.
<!-- /re-report -->
