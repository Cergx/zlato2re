# Iteration1024 — RE-C029 r4 — the controlled actor's appearance resource set, recovered exactly

**Cycle**: RE-C029 revision 4 (G6, N=3 new starts, review baseline 1021) — **3 of 3 r4 starts consumed; this is
the cycle's TENTH and FINAL unique start (10 of 10)**. The r4 review falls due immediately after it and the
cycle must be closed by it.
**Outcome**: the answer. No production code changed and no native runtime was launched — the milestone is a
packaged-content recovery over the retained census.

## The controlled actor is the `hero` resource family

A family spanning namespaces the retained prior art never covered:

| role | members |
|---|---|
| descriptor | `scripts\persons_res\hero.prs` (440 bytes) |
| body/audio descriptors | `scripts\shaders\persons\hero\{die.ssh, suffer.ssh, steps\{grass,ground,sand,snow,stone,water,wood}.ssh}` — 9 members (134/251/435/331/317/315/325/381/425 bytes) |
| sounds | `sounds\persons\hero\*` — 51 members |
| other | `scripts\hero.scr`, `scripts\herowear.scr`, `scripts\inventory\hero_items.inv`, `sdb\hero.sdb` |

The descriptor declares the hero's per-surface shaders and its death/suffer sounds:
`die: "persons\hero\die.ssh"`, `suffer: "persons\hero\suffer.ssh"`, and a `moved` block with `step: 3` and
`step: 9` plus `grass/ground/sand/snow/stone/water/wood: "persons\hero\steps\<surface>.ssh"`. The `.prs`
paths are relative to `scripts\shaders\`.

## What an `.ssh` is

A **shader/audio descriptor, not a sprite**. `steps\ground.ssh` declares min_dist 3, max_dist 200, vol 1.0,
eax_factor 0.8, loop 0, 3d 1 and the four footstep waves
`sounds\persons\footsteps\common\ground\ground_1..4`; `die.ssh` declares the wave `sounds\persons\hero\die`.

## The namespace discovery

`scripts\persons_res\` holds **277** members — `hero.prs` plus 276 per-person `.prs` files — and
`scripts\shaders\persons\<family>\` the matching `.ssh` bodies (9 for `hero`, 26 for the priest's
`l0.p1161_high_priest_cult_heroes1`).

The parallel case is exact, and it is the **positive native-backed join**: the *priest's* descriptor
`scripts\persons_res\l0.p1161_high_priest_cult_heroes.prs` names
`persons\L0.P1161_High_Priest_Cult_Heroes\steps\stone.ssh`, and the **client's own memory** (the
Iteration1023 dumps) held that exact string — so the client reads these per-person `.prs`-derived resources
at runtime.

## The valid wrong-identity discrimination is established

The port's RL_5 controlled-actor stand-in is the `persons.pak` family `l0.p1035_siger` (reached through
`scripts\persons\l0.p142_siger.scr` → res_name `L0.P1035_Siger`), while the controlled actor's own family is
`hero`. **Different families, different namespaces** — and the `persons.pak` chain is not executed for the
observed actors (Iterations 1021/1022). The port's binding is therefore **not** the controlled actor's native
appearance resource.

## What is still not recovered — stated plainly

The **visual sprite** of the controlled actor and the party-spawn body producer: the `.ssh` are audio/shader
descriptors, so the sprite-level body is the engine-built composite (the `.prs`'s `material_armor` /
`material_weapon` plus the wear kit and the inventory). The `.ssh`/material/kit decode is the next piece of
work — it is not smuggled into this start.

Also open: the port still displays the chain-resolved PORT_ONLY Siger stand-in (which is now *known* to be a
different family); the client's startup window remains unobserved (DXWnd launches the game, so the client's
LOAD_DLL stop is unreachable by attaching); and the instrument still has no positive end-to-end confirmation
at the appearance sites.

## Accounting

**10 of 10 unique starts consumed; r4 exhausted 3 of 3.** The r4 review falls due immediately and the cycle
must be closed by it — no further start is possible, and a closed cycle requires ONE fresh
`re-results-reporter` dispatch (Luna/@task) with a verified receipt before any successor cycle is planned.

## Artifacts

`evidence/product-iteration-1024.json`; the retained census and dumps under
`runs/iteration1020-person-id-capture/newgame/`.
