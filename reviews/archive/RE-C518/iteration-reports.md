<!-- re-reports {"cycle_id":"RE-C518","revision":1,"review_baseline":2644,"N":1,"execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C518 r1/G3: one bounded native observation, both baselines 2644.
Sole authorized start and review deadline 2645; one autonomous disposable
session at most. C517's zero-start final plan and REPORTS are archived
verbatim; no carry-over and no C517 reporter. C516 reporting is settled.
Record the start before preparation; any failed pre-launch gate means no
launch. Close/review at 2645, one C518 reporter after activation of paused
C519, then pause. No relaunch, retry or `/loop`.

<!-- re-start {"iteration": 2645, "iteration_id": "Iteration2645", "cycle_id": "RE-C518", "started_utc": "2026-12-02T15:55:45.490339+00:00"} -->

<!-- re-report {"iteration": 2645, "iteration_id": "Iteration2645", "cycle_id": "RE-C518", "outcome": "partial", "body_sha256": "7f420e7ea52111fbac395c1965248a7ded5ad64d3e1088f1bd9673ee0c5d55c4"} -->
# Iteration 2645 (RE-C518) — load/hero confirmed at key 1; worn equipment unconfirmed

## Pre-launch gates

Scene journal (independent of observer READY and of key 22) tested on exactly two
synthetic inputs: (A) no world -> `load_not_complete`; (B) a loaded scene whose
client-proxy hero key is 7 and whose hero object carries base UIDs 702/297/381 ->
`loaded_hero_found`, hero_key 7, `hero_is_22:false`, equipment present. The two
states are distinct; the test pair and script digests are pinned in the driver.
`scene_journal.py` sha256 `23dee5af…`; test script `3c0dff91…`; output
`245bd312…`.

Reverse observer parameterized by the resolved hero key and preflighted without a
game: target 22 and target 7, each with non-hero source, populated and empty
resource-row branches, `FACTOR_RETURN 22` on the independent slot, wrong-context
and source==hero refusals, <=4 hardware slots. `Observe.exe` sha256
`80ab092e…`; preflight `preflight.json`.

## Session

Game PID 9224, DXWnd 14296, nonce `b8c059e51248802e`; Server base 0x14000000,
Client base 0x12000000. Second-menu-row load gate passed (row means 131.36 vs
142.63) and activate clicked. The independent journal recorded 96 pre-load states
`loaded_hero_unconfirmed` (client-proxy key -1, `hero_key_out_of_table`) and then
`loaded_hero_found`: **hero key 1**, life 80, actor name `Hero` at offset 76.

Scene: actor 1 `Hero` (life 80), actor 2 `Zemfira` (life 44, name at offset 86),
actor 3 alive and unnamed (life 99), actor 0 dead. The content-identified
`slot1.sav` (sha256 `a52e2e80…`) names Ilon/Zemfira; Zemfira is live-confirmed by
name and the second companion is present. The load and managed hero are confirmed.

Equipment: the live hero object's 0x8000-byte window contains none of the base
UIDs 702/297/381; `equipment_all_present` is false. The save's base UIDs are not
live proof and no live worn-slot/handle source was available. First unconfirmed
condition: **`worn_equipment_unconfirmed`**. The driver stopped before the
observer started and before any combat input; no strike, reverse call, row, term
or factor exists.

## Save, cleanup, and what became known

`slot1.sav` and `live/slot1-source.sav` both remain sha256 `a52e2e80…`; no
equipment change; no game process remained; the phaseb directory is empty (the
observer was never started). The session is consumed; no relaunch, retry or
`/loop`.

The C516 failure is resolved diagnostically: the managed hero key in this save is
**1, not 22**. The C516 hero-key-22 READY gate could not fire, and the load had in
fact completed. The split journal now distinguishes the pre-load unconfirmed state
(proxy key -1) from the loaded hero-found state (key 1) and records the scene
without depending on READY. The worn-item live confirmation remains the open gate;
the base UIDs are not in the hero object window, so a future session needs a live
equipment source (client character sheet or equipment handles/item list) and the
observer target must be key 1 (or the found key) before any combat.
<!-- /re-report -->
