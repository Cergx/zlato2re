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
