# Iteration1023 — RE-C029 r4 — the delivered record carries no appearance descriptor

**Cycle**: RE-C029 revision 4 (G6, N=3 new starts, review baseline 1021) — 2 of 3 r4 new-interval starts consumed.
**Outcome**: the r4 question is answered. No production code changed.

## What the census addresses turned out to be

The client's **string pool holding the level's SEF text**, not binary records. The dumps show the SEF keys
as adjacent strings — for `L1_3.P1_Kotar`: `name: `, `"L1_3.P1_Kotar"`, `position `, `284 68 `,
`literary_name `, `scr_inv `, `"inv002_rich_spearman"` and the dialogue path
`"l1_1\l1_2.p382_weaponary_leader.d382.age"`. The other neighbourhoods are the same pool: a trigger
(`L1_3_T16_to_open_sklad`), a literary name (`elya`), a sound directory (`sounds\persons\hero\`) and a
shader path (`L0.P1161_High_Priest_Cult_Heroes\steps\stone.ssh`).

**`.ssh` is a shader, not a sprite**: `scripts.pak` holds 2502 `.ssh` members (e.g.
`scripts\shaders\attack\01.ssh`), 1456 of them under a `steps\` subdirectory, and **no other pak holds
one** — so that neighbour is not an appearance descriptor.

## The delivered record carries no appearance

The l1_3 SEF source (`levels\single\l1_3\l1_3.sef`, 6964 bytes) defines each entity with **name** (the
person id), position, literary_name, direction, route_type, route, radius, delay_min, delay_max, tribe,
scr_dialog and scr_inv. The complete key census is: literary_name, cell_00…cell_05, cursor_name,
script_name, is_active, position, direction, cells_name, inv_name, is_visible, route_type, radius,
delay_min, delay_max, tribe, scr_dialog, scr_inv, route, literary_name_open, literary_name_close,
is_transition, is_opened.

**There is no sprite, model, mesh, animation or appearance field anywhere in it.** And the `PAD `
descriptor header was found in **neither** census — before the level load or after it — so the
`persons.pak` data is not in the client at all. Together with 1021/1022 (the chain's resolver never
executes), the `persons.pak` person chain is not the runtime appearance path for the observed actors.

## A positive party lead

The controlled actor **does** have a packaged resource namespace: `sounds\persons\hero\` exists in
`sounds.pak` with **51 members** (the hero's attack sounds: hand, t_axe crushing/distance/hacking/
pricking, …), and the string `sounds\persons\hero\` sits in the client's memory right beside the entity
strings — so the `hero` family is a real packaged namespace, not a placeholder. The level persons have
their own sound families in the same namespace.

## The r4 answer

The delivered entity record carries **no** appearance descriptor, and the `persons.pak` chain is **not
executed**, so the controlled actor's appearance is **built at runtime** rather than resolved from a
delivered id. The `hero` namespace is the concrete lead for what the party actually is, and the
appearance side of that namespace — plus the party-spawn/body producer that builds it — is the next
target.

## Not claimed

No appearance resource recovered; no native party appearance resource; no attributable native actor view
comparison; and the instrument still has **no positive end-to-end confirmation at the appearance sites**
(the liveness control validates the plumbing, not the appearance path). The client's startup window
remains unobserved — the game process is created by DXWnd, so the client's LOAD_DLL stop is unreachable
by attaching.

## Cleanup — the full retained checklist, all passed

HKCU restored · both owned processes terminated · no owned orphan · the disposable reset with its baseline
hashes matched and `external_writes` false · the immutable input signatures unchanged for all three roots ·
the probe's own INT3 restore verified. The run was **unmonitored**.

## Artifacts

`runs/iteration1020-person-id-capture/newgame/` — `run-manifest.json`, `probe-result.json` (census hits
with their addresses, the record dumps with their strings, the liveness hits, the drive steps, the cleanup
checklist) and the gate frames. `evidence/product-iteration-1023.json`.
