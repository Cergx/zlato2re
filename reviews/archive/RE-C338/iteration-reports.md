<!-- re-reports {"cycle_id":"RE-C338","revision":1,"review_baseline":2218,"N":4} -->

# Active autonomous RE iteration reports

RE-C338 r1/G5/N4 — Switch saved cave and Commander chapters in one Journey.
Cycle and review baseline 2218; first 2219; review by 2222.
The closed C337 reports are archived verbatim in `reviews/archive/RE-C337/iteration-reports.md`.

<!-- re-start {"iteration": 2219, "iteration_id": "Iteration2219", "cycle_id": "RE-C338", "started_utc": "2026-11-20T23:10:57.025871+00:00"} -->

<!-- re-report {"iteration": 2219, "iteration_id": "Iteration2219", "cycle_id": "RE-C338", "outcome": "completed", "body_sha256": "d4f8c5d3ba529b53163baac57d919b6cc915aca34484d028dd5f46307068e137"} -->
## RE-C338 r1 / iteration 2219 — reciprocal earned-checkpoint Load

Goal: switch the earned schema21 cave and schema22 Commander chapters in one held Journey without Restart, relaunch, travel or replay.

Implementation: `walk_load_l21_2_position` now admits the closed cave-returned Commander origin (`l10_1`, target `210,125`, entry `L10_1_e_L10_5`) and reuses that `l10_1` scene as the stored origin. `walk_load_cave_returned_commander_position` now admits the closed cave origin (`l21_2`, entry `L21_2_e_L10_5`). No schema, profile, admission, `l10_2` guard, loader or publication path changed.

Observed: pinned schema22 started at `2454,1186` with L12=2/L13=1 and owner 532×1+812×1000. Ordinary Load installed schema21 at cave `1182,3046`, L12=1/L13=1, same owner and `tg_exit_L10_5.scr`. A valid document mutated only to `L10_1_e_L10_2` refused at the identity guard with source and bytes unchanged. A real late speaker-marker preparation fault after destination install retained the cave scene/walker/XY/progress, installed photo, markers and size, and both documents; the same Load retried and published the Commander state at `2454,1186` with L12=2, live `tg_exit_L10_5.scr` and the shared owner. Open produced actual page7649 with 7650/7651; offered reply7651 closed with no item command, no owner/request/script-move change, wrote its authored L12=1.0 and retained P551=1.

Artifact: `runs/c255-acq-20261120T230716Z-7200-116300/c338-shots/c338-switch.json` SHA `5226ae90…`. Tests: C338 OK 7.640s; C337 regression OK 23.405s; C335 regression OK 17.439s. Both stored documents remained byte-identical.

Limits: PORT_ONLY generated/invoked Tk, same-process GUI only, full desktop foreground/pump envelope partial, late fault covers marker preparation rather than every publication primitive, 7650 was not consumed as cave-side proof, the `L10_1_e_L10_2` branch was preserved without a fresh run, and there is no native parity or measured optimization. Late begin recorded at 23:10:57Z after substantive work; disclosed and counted.
<!-- /re-report -->
