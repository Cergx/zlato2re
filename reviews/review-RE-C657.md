# RE-C657 r1 review — close COMPLETED at revision 1

Verdict: **COMPLETED rule met. RE-C657 closes COMPLETED at revision 1
with one counted start (2973); five interval starts and nine ceiling
starts are surrendered at this early acceptance review.** The bundled
start bound, by traced sampler rows, feet entry into the trigger_1
active mask: from the asserted outside stand the hover at the mask
representative point did not fire, one representative click walked
the hero on foot onto an exact active pixel, and the transition
loaded to the packaged L25_2 entry ~0.75 s later, ~118 px short of
the click destination. The implicated port divergence (pre-fix
endpoint cell (32,39) holds 0 active pixels) was real, and the
edge-flagged `walk_exit_plan` fix goals native-free active mask
cells for this edge only. Successor RE-C658 takes a distinct
deliverable (reverse L1_2 -> L1_3 pedestrian edge, trigger_57). No
successor execution in this dispatch.

## Independently checked (2973)

- Census recomputed through the actual consumers
  (`travel.native_trigger_domain` / `native_trigger_point` /
  `entry_point`, `runs/re-2973/census.py`): asset1, stored origin
  (380,227), rectangle 145x130, bbox [382,230,522,353], 11809
  active, representative (427,230) HIT idx127 — exact as retained.
  Cell (32,39) (pre-fix port endpoint (390,355)) holds **0 active
  pixels**; (390,355) itself is transparent; arrival cell (39,41)
  holds 0; mask cell (38,38) holds 103.
- Session pid20592: reader gate+hit exact (3714,2470)/(309,274),
  hit == hero pointer 285486296 retained (`hit1.jsonl`); T23 arrival
  (39,41) key3 reproduced (`drive.jsonl` t23_arrival). Sampler
  owned and terminated in-driver (`drive6.py`); continuity
  **recomputed from `pos.jsonl` timestamps: 1597 rows, max gap
  0.26 s**.
- Discrimination (risk 1, the decisive leg): stand asserted in code
  (`assert_stand`, `assert ok`) and logged **d=0 at (474,373)
  before both the hover leg and the representative click**. Sampler
  rows show the hero stationary at (474,373) from t373.6 to t389.9
  through the >=6 s hover plus watch at representative (427,230) —
  **no fire** (`hover_result: no_transition`). After the ONE
  representative click (unix 1797957266.49, stand d=0), the next
  distinct position is **(465,348), an exact HIT pixel (idx127) in
  mask cell (38,38)**, held for 3 rows (~0.75 s), then None (load),
  then arrival (173,389)/(2082,3505) at t391.162. The destination
  (427,230) was never reached. Cursor-only (fire from the stand on
  hover/click) is refuted by the hover control and the intermediate
  HIT row; sprite-stop+cursor (stop near endpoint (390,355), fire
  at unchanged pos) is refuted because the hero never occupied that
  cell and the load followed entry onto the HIT pixel mid-walk.
  Stale-output / different-field-order variants do not also pass:
  the traced intermediate position is required by the observed row
  sequence.
- Arrival signature (risk 3): `travel.entry_point` returns the
  packaged cell pair; entry `L25_2_e_L25_1` is (173,389) and its
  anchor x*12+6, y*9+4 = (2082,3505) is exactly the observed
  arrival pos/grid. The plan body's "(14,43)" arrival-cell text is
  an **erratum** (preregistration and evidence correctly used
  (173,389)); it does not affect the binding.
- Port consumer (risk 2): fix read directly in
  `replay/placed_terminal.py` (`l251_l252_feet_edge`, l25_1 /
  tg_exit_L25_2.scr / L25_2; trigger_11 branch generalized via
  `_feet_asset` = 1 for this edge, 11 otherwise — no other branch
  behavior change in the diff). Reviewer probe through
  `walk_exit_plan('tg_exit_L25_2.scr')` from entry (39,41) after the
  fix: endpoint (402,247), cell (33,27) with 46 active pixels, in
  `feet_entry_cells` (119 cells). New reverse test in
  `tests/test_exit_goal.py` retained; hashes of both files match the
  evidence sha256 fields. Retained log `test-exit_goal.log` shows
  7 tests OK; the RED-before-fix step and the other control counts
  rest on the executor's report (no RED log retained) — parent
  reruns.

## Corrections to the 2973 evidence claims

1. **Named reset artifact is empty.** `runs/re-2973/reset-output-
   20261222T163507Z.json` is 0 bytes (sha256 e3b0c442… = empty-file
   hash, as recorded in `analysis.json`), so the evidence sentence
   "captured reset artifact baseline true (reset-output…)" is not
   supported by that file. The substantive retained support is the
   post-close block in `runs/re-2973/launch.log`
   (`reset:true, baseline_hashes_match:true`) followed by a runner
   `COMPLETED` block (steps 0, error null), after the recorded
   WM_CLOSE (`close.jsonl`). Unlike C656 (runner FAILED), the reset
   here is corroborated; the filename claim is corrected, and the
   successor pre-begin gate still re-verifies runtime cleanliness.
2. **"(14,43)" plan text is wrong** (see arrival signature above);
   (173,389) is the entry cell pair and the verified signature.
3. **Loose sprite-stop wording.** The evidence/conclusion phrase
   "hero passed port endpoint region into active cells" overstates:
   the traced path (474,373) -> (465,348) never occupied endpoint
   cell (32,39). The refutation rests on the never-occupied
   endpoint cell plus the hover control, stated as above.
4. **Feet-goal leg never executed** (the representative click fired
   first; the driver branches to the feet click only when no outcome
   was reached). The plan sequence listed it as the following leg;
   the rivals are nevertheless separated by the traced rows above.
   Likewise "stand asserted before every priced leg" holds for every
   *executed* priced leg (hover and representative click, both d=0);
   the feet-leg assert exists in code but was not reached.
5. **Residual limit (not a blocker):** the mouse remained parked at
   the clicked representative point during the walk, so a
   "click-armed cursor + feet entry" variant is not separated from
   pure on-foot entry by this trace — the same residual carried at
   the C654/C655 closures. The port consumer clicks a mask-cell
   destination in ordinary play, so the fix is unaffected.
   Reopening discriminator: walk into the mask with the cursor
   parked off-mask.

## Why COMPLETED now, and the successor

The pre-registered rule (own gate+hit; T23 arrival reproduced;
rivals separated by traced position with asserted stands;
transition to the packaged entry; implicated port consumer
reproduced under the bound rule with controls intact) is met on
retained, reviewer-recomputed rows. No further start on this edge
could change the verdict. Successor **RE-C658** takes the distinct
reverse pedestrian edge **L1_2 -> L1_3 through tg_exit_L1_3.scr
(trigger_57)** on the proven C654 fresh-start -> trigger_11 route
(arrival control in L1_2 at (309,51)): reviewer probe at this close
through `walk_exit_plan('tg_exit_L1_3.scr')` gives endpoint (3726,400)
cell (310,44) with 0 active pixels, a divergence candidate the
successor census must confirm numerically before load. The GM park
(C656 boundary (d)), the L1_2_10 detour park (C653 boundary (a)),
and all other carried parks are untouched.

## Carried limits

- Exact firing pixel between sampler rows (~0.25 s) unseparated
  beyond the traced HIT pixel (465,348); internal predicate beyond
  active-pixel entry untraced; transfer beyond trigger_1 unproven
  (fix edge-flagged asset1 only).
- Click-armed-cursor residual (correction 5); RED-before-fix log not
  retained (GREEN retained, parent reruns); named reset-output file
  empty (correction 1) with runtime cleanliness to re-verify at the
  successor pre-begin gate.
- Parked boundaries unchanged: L25_1 global-map entry at C656
  boundary (d) (exact (1199,1227)-stand replay named there);
  destination selection inside map mode unobserved; POISON_DMG
  factor branch PARKED per C648; sheet-effect mechanism gate parked
  after C646; 0x20 status-record branch PARKED per C630; Training
  cross-record stage unobservable per C629; tick tail parked after
  C631; capacity branch PARKED per C627; product-level clock-gated
  template rows PARKED per C633; dark_boiling_blood reopening only
  on an independently verified learned source per C650; L1_2_10
  detour stays C653 boundary (a). G2 remains PARTIAL; G4 remains
  PARTIAL.
- Optimization: no measured bottleneck; the owned in-driver sampler
  with timestamp-asserted continuity is the retained method. No
  user assistance required.
