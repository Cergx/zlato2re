# RE-C658 r1 review — close COMPLETED at revision 1

Verdict: **COMPLETED rule met. RE-C658 closes COMPLETED at revision 1
with one counted start (2974); five interval starts and nine ceiling
starts are surrendered at this early acceptance review.** The bundled
start bound, by traced sampler rows, feet entry into the trigger_57
active mask: from the asserted outside stand the hover at the mask
representative point did not fire, one representative click neither
fired nor walked the hero, then one feet-goal click walked the hero
on foot onto an exact active pixel in cell (315,45), and the
transition loaded to the packaged L1_3 entry ~0.75 s later. The
implicated port divergence (pre-fix endpoint cell (310,44) holds 0
active pixels) was real, and the edge-flagged `walk_exit_plan` fix
goals native-free active mask cells for this edge only. Successor
RE-C659 takes a distinct deliverable (L1_2 -> L1_2_8 pedestrian edge,
trigger_42). No successor execution in this dispatch.

## Independently checked (2974)

- Census recomputed through the actual consumers
  (`travel.native_trigger_domain` / `native_trigger_point` /
  `entry_point`, `runs/re-2974/census.py`): asset57, stored origin
  (3730,261), rectangle 122x232, bbox [3733,281,3849,448], 9384
  active, representative (3843,281) HIT idx57 — exact as retained.
  Cell (310,44) (pre-fix port endpoint (3726,400)) holds **0 active
  pixels**; (3726,400) itself is outside the domain; feet-goal cell
  (315,45) holds 108; mask cells 112.
- Session pid20288: reader gate+hit exact (3354,643)/(279,71),
  hit == hero pointer 286386840 retained (`hit1.jsonl`); trigger_11
  arrival (309,51) key76 reproduced (`drive.jsonl` t11_arrival).
  Sampler owned and terminated in-driver (`drive7.py`); continuity
  **recomputed from `pos.jsonl` timestamps: 535 rows, max gap
  0.50 s** — exact as retained.
- Discrimination (risk 1, the decisive leg): stand asserted and
  logged **d=0 at (3714,463) before the hover, representative-click
  and feet legs**. Sampler rows show the hero stationary at
  (3714,463) through the >=6 s hover at representative (3843,281)
  (no fire) and through the 15 s watch after the ONE representative
  click (no transition, and the hero **did not walk at all** — every
  `repclick_watch` row key76 (3714,463)). After the ONE feet click
  at goal (3786,409), distinct sampler positions advance
  (310,50) -> (311,49) -> (313,47) -> **(315,45) at (3784,409)**,
  held 3 rows (~0.5-0.75 s), then None (load), then arrival
  (102,2920)/(8,324) at key22. Reviewer queried the traced points
  through `native_trigger_point`: (3722,456) outside, (3740,443)
  and (3762,426) transparent, **(3784,409) HIT idx57** — the load
  followed entry onto the first traced active pixel, ~2 px short of
  the clicked destination. Cursor-only firing (hover/click on a HIT
  point with the hero outside the mask) is refuted by both the hover
  control and the representative-click leg; sprite-stop at the port
  endpoint cell (310,44) is refuted because the hero never occupied
  that cell and the load followed the traced walk into cell (315,45).
  Stale-output / different-field-order variants do not also pass:
  the traced intermediate walk rows are required by the observed
  sequence. Arrival signature (risk 3): `travel.entry_point` gives
  `L1_3_e_L1_2` (8,324) dir7, anchor x*12+6/y*9+4 = (102,2920) —
  exactly the observed arrival pos/grid.
- Port consumer (risk 2): fix read directly in
  `replay/placed_terminal.py` (`l12_l13_feet_edge`, l1_2 /
  tg_exit_L1_3.scr / L1_3; `_feet_asset` = 57 for this edge, 1 for
  trigger_1, 11 otherwise — no other branch behavior change; the
  branch runs only where the stored exit cell is admission-blocked,
  with the approach fallback preserved below). Reviewer probe
  through `walk_exit_plan('tg_exit_L1_3.scr')` from entry (309,51)
  after the fix: endpoint (3750,391), cell (312,43) with 106 active
  pixels, in `feet_entry_cells` (72 cells). New reverse test in
  `tests/test_exit_goal.py` retained; hashes of both files match the
  evidence sha256 fields. Retained log `test-exit_goal.log` shows
  8 tests OK; the RED-before-fix step and the other control counts
  rest on the executor's report (no RED log retained) — parent
  reruns.

## Corrections to the 2974 evidence claims

1. **Feet-leg stand assert is logged but not enforced in code.**
   `drive7.py` asserts `ok` before the hover and representative
   legs, but the feet leg emits `stand_ok` without an `assert ok`
   line. The logged `feetclick_stand_assert` shows d=0 at
   (3714,463) immediately before the click, so the binding is
   unaffected; the successor driver should enforce every leg.
2. **"157 bytes" erratum.** The evidence/preregistration text gives
   the pre-begin reset capture as 157 bytes; both
   `prebegin-reset.json` and `reset-output-20261222T165030Z.json`
   are 164 bytes (non-empty, `baseline_hashes_match:true`, sha256
   e3f848bb… matching `analysis.json`). The substantive claim
   holds; the C657 empty-file defect is not repeated.
3. **Runner cleanup FAILED block stands, honestly disclosed.**
   `launch.log` carries a runner `FAILED` block ("game cleanup:
   owned PID image path changed; refusing termination", steps 0)
   after the reset-true block. The recorded WM_CLOSE
   (`close.jsonl`, close:true) had already ended the game, so the
   cleanup termination refusal raced the exit; the post-session
   recapture after PID-gone is the non-empty baseline-true file
   above. Unlike C656, the reset itself is corroborated by the
   retained capture; the successor pre-begin gate still re-verifies
   runtime cleanliness.
4. **Sprite-stop wording narrowed.** The feet destination was
   itself inside the mask, so the hero reaching (3784,409) and
   holding ~0.75 s before the load does not by itself separate
   pure on-foot entry from "stop on the active destination with
   the cursor parked there". The separation rests on the bundle:
   hover no-fire, representative click no-fire/no-walk from the
   asserted stand, and the load only after the traced HIT cell.
   The preregistration's sprite-stop text also carries a C657
   copy leftover ("(390,355)"); the operative rival (fire at the
   port endpoint cell without entering active pixels) is refuted
   as stated above.
5. **Representative-click no-walk is recorded unfitted** (evidence
   correctly declines to choose between an unreachable destination
   cell and an ignored click; the representative point sits on the
   bbox edge y=281). It does not weaken the bundle: a click on a
   HIT point produced no fire and no walk, which is exactly the
   cursor-only refutation.
6. **Residual limit (not a blocker):** the mouse remained parked at
   the clicked feet-goal point during the walk, so a
   "click-armed cursor + feet entry" variant is not separated from
   pure on-foot entry by this trace — the same residual carried at
   the C654/C655/C657 closures. The port consumer clicks a
   mask-cell destination in ordinary play, so the fix is unaffected.
   Reopening discriminator: walk into the mask with the cursor
   parked off-mask.

## Why COMPLETED now, and the successor

The pre-registered rule (own gate+hit; trigger_11 arrival control
(309,51) reproduced; rivals separated by traced position with
asserted stands; transition to the packaged entry; implicated port
consumer reproduced under the bound rule with controls intact) is
met on retained, reviewer-recomputed rows. No further start on this
edge could change the verdict. Successor **RE-C659** takes the
distinct pedestrian edge **L1_2 -> L1_2_8 through
tg_exit_L1_2_8.scr (trigger_42/asset42)** on the proven fresh-start
-> trigger_11 route (arrival control in L1_2 at (309,51)): reviewer
probes at this close through the actual consumers give native BFS
from the arrival stand reaching 38 exact active positions (nearest
(3486,1381), 126 steps) and the current
`walk_exit_plan('tg_exit_L1_2_8.scr')` endpoint (3426,1390) cell
(285,154) with 0 active pixels — a divergence candidate the
successor census must confirm numerically before load. The GM park
(C656 boundary (d), exact (1199,1227)-stand replay named there),
the L1_2_10 detour park (C653 boundary (a)), and all other carried
parks are untouched.

## Carried limits

- Exact firing pixel between sampler rows (~0.5 s) unseparated
  beyond the traced HIT pixel (3784,409); internal predicate beyond
  active-pixel entry untraced; transfer beyond trigger_57 unproven
  (fix edge-flagged asset57 only).
- Click-armed-cursor residual (correction 6); feet-leg stand assert
  unenforced in code (correction 1); RED-before-fix log not retained
  (GREEN retained, parent reruns); runner FAILED cleanup block on
  record (correction 3) with runtime cleanliness to re-verify at the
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
