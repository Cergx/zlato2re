<!-- re-reports {"cycle_id":"RE-C343","revision":1,"review_baseline":2223,"N":4} -->

# Active autonomous RE iteration reports

RE-C343 r1/G4/N4 — Walk into the palace from the paid Journey.
Cycle and review baseline 2223; first 2224; review by 2227.
The closed C342 reports are archived verbatim in `reviews/archive/RE-C342/iteration-reports.md`.

<!-- re-start {"iteration": 2224, "iteration_id": "Iteration2224", "cycle_id": "RE-C343", "started_utc": "2026-11-21T00:20:33.808374+00:00"} -->

<!-- re-report {"iteration": 2224, "iteration_id": "Iteration2224", "cycle_id": "RE-C343", "outcome": "completed", "body_sha256": "3cf6591dd177afbe2fb6988e9a70d4e1b64faa0f65ccd3cbeaaa0348ef67c40f"} -->
## RE-C343 r1 / iteration 2224 — exact palace walking edge

Goal: carry the earned paid Journey through the exact `l10_2 → l10_2_1` handoff, walk to one placed palace speaker, play an authored reply and return without losing the paid pair.

Implementation: added only `('l10_2','tg_exit_L10_2_1.scr','l10_2_1')` to `WALK_EDGE_DESTINATIONS` and updated the refusal text. Existing mask-point selection, packaged edge resolution, destination scene/Player staging and reverse travel path are unchanged; `WALK_DESTINATIONS`, schemas and other edges are untouched.

Pre-change control: current pre-change code restored paid2 to `l10_2` and `walk_travel('l10_2_1','tg_exit_L10_2_1.scr')` refused `walk mode supports only ... not l10_2_1` without mutation. Log SHA `51618f3d…`.

Preflight: packaged forward edge resolved `L10_2_1_e_L10_2` (152,304,direction0) with `trigger_1.csx` active representative point(426,472); reverse resolved `L10_2_e_L10_2_1` (38,64,direction5). `l10_2_1.lvl` (SHA `50b49873…`), single `l10_2_1.sef` (SHA `6d15add6…`) and lightmap (SHA `2686749a…`) loaded.

Observed: an injected destination Player-preparation failure on the exact mask-selected action retained source scene/walker identity, XY318,2497, entry `L10_2_e_L10_1`, committed, paid owner/ledger, no page and the same selected script/point. The identical action then installed `L10_2_1_e_L10_2` at computed clear Player1830,2740 with carried state unchanged.

`walk_go` reached P253 Kings Guard at3906,2608; actual page16079 offered16080/568. Offered16080 returned page16082, wrote `hero_has_propusk_to_king=0.0`, emitted no item commands or quest requests and retained owner 532×1+812×995 and sole recipient5. After Dismiss, mask-selected `tg_exit_L10_2.scr` returned `L10_2_e_L10_2_1`; a legal destination step moved to462,592 with the paid pair/ledger intact and paid2 bytes unchanged.

Artifact: `runs/iteration2224-c343/c343-palace.json` SHA `646dfa25…`. Tests: palace OK4.797s; C334+C342 regression OK36.297s.

Limits: PORT_ONLY exact palace edge, generated/invoked terminal movement, no native/captured trigger or landing parity, no graphical/desktop assertion, no new save schema or general palace progression; page16082 was dismissed rather than explored; optimization UNMEASURED.
<!-- /re-report -->
