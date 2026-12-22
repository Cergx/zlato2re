<!-- re-reports {"cycle_id":"RE-C648","revision":1,"review_baseline":2959,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2960, "iteration_id": "Iteration2960", "cycle_id": "RE-C648", "started_utc": "2026-12-22T09:28:47.897528+00:00"} -->

<!-- re-report {"iteration": 2960, "iteration_id": "Iteration2960", "cycle_id": "RE-C648", "outcome": "completed", "body_sha256": "7e3aaa27fa2d6f113054c716933a106bdd49719a30c86260395f8324cf02227d"} -->
RE-C648 r1, iteration 2960 (producer bind leg).

Statically bound the native poison factor getter FUN_1400a2b8 in Server.dll:
the modifier aggregate FUN_14007fb0 runs with base = the target's skill 20 and
modifier id 3 (resist_poison), then the value is rounded, +10 per target skill
17/1/20 above 4, +30 when the addon setting is on and skill 1 above 14, clamped
to [0, 90]. The port's physical_resist_pct matches this with the base being
skill 20 rather than 0.

The producer join table shows a required input that is not derivable from
port-held battle state: the target actor's effect-3 modifier records. The
battle models only status records (empty on Zemfira before the cast in
capture71) and carries no worn-item rows for the NPCs; the target skills are
readable from the person templates but are not passed either.

Per the decision rule the wiring leg stops here: no factor constant was
substituted, no per-entry table added, no product code or tests changed. The
factor branch parks with the join table and the missing input named. The
retained rolls cannot discriminate the factor for this entry (the appended
amount roll is independent of it and the target delta is 0).
<!-- /re-report -->
