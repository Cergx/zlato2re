# RE-C661 r1 review — close COMPLETED at revision 1

DISPOSITION: close-completed

Verdict: **COMPLETED rule met as narrowed below. RE-C661 closes
COMPLETED at revision 1 with one counted start (2978 completed;
five interval starts and nine ceiling starts surrendered at this
early acceptance review; review was due after 2983).** The frozen
census rule selected tg_exit_L1_1.scr (asset51) first: pre-fix
endpoint (3618,2641) cell (301,293) 0 active px, `feet_entry:
false`, no CGRP group intersecting the mask (no door/CG
precondition), 660 reachable active cells closed=open (`census.json`
screening + `preregistration.json`, frozen before load; later
divergences asset49 CG_kuzna and asset30 CG_dvuhet recorded in the
same screening, not selected). Session 1 fired the transition on
the feet click but delivery-skipped hover/rep (domain representative
(4028,2645) derives to screen x=1020 at the max-east camera,
outside the driver margin); the plan's single retry session —
materially changed delivery, hover/rep priced at the nearest HIT
active pixel (4000,2651), screen-inside — passed its own gate+hit,
reproduced the trigger_11 arrival (309,51) under an owned sampler
continuous through every priced leg (1410 rows, 355.2 s, no gap
>1 s, zero skipped legs), refuted cursor-only at the asserted stand,
and walked the hero onto the clicked active pixel (4000,2651) cell
(333,294) inside the mask, transitioning to the packaged L1_1 entry
(36,60) pos (438,544). The edge-flagged asset51 port fix (including
the free-center branch-entry generalization for this edge only)
goals an active mask cell through the ordinary exit walk (endpoint
(3738,2794) cell (311,310), 6 active px). Successor **RE-C662**
takes the next screened divergence, tg_exit_L1_2_5.scr (asset49,
CG_kuzna). No successor execution in this dispatch.

## Independently checked (2978)

- Selection discriminates: the unchanged port would not pass — its
  census endpoint (3618,2641) cell (301,293) holds 0 active px with
  `feet_entry: false` (`census.json` selected_detail port_plan,
  `preregistration.json` port_pre_fix), and the retained pre-fix RED
  log proves it through the actual consumer: `test-exit_goal.log`
  (23:17:05) FAILs `test_exact_l1_2_trigger51_feet_goal` with the
  plan endpoint (3618,2641) and no `approach_cells`. After the final
  `placed_terminal.py` edit (23:18:19) the rerun `test-exit_goal2.log`
  (23:18:37) is 11 OK, with exit_point / ground_movement /
  kotar_terminal_checkpoint OK after it. The pin
  (`tests/test_exit_goal.py:108`) asserts asset_index 51, endpoint
  cell in the native mask cells and in `feet_entry_cells`, frozen
  state unchanged — through the actual `walk_exit_plan` consumer
  (`replay/placed_terminal.py:5293` `l12_l11_feet_edge` triple-keyed
  level/script/target, asset-51 refusal guard at :5349, `_feet_door`
  None for this edge). A stale census read cannot fit the changed
  endpoint; the RED→GREEN pair on retained logs is the
  discrimination.
- Gate+hit exact in both sessions: `analysis.json` gate hero
  (3354,643)/(279,71) key22 in drive11 and drive12. T11 arrival
  (309,51) pos (3714,463) in-driver in both. Retry sampler owned
  in-driver through EVERY priced leg: 1410 rows, 355.2 s span,
  `gaps_over_1s: []`, 41 arrival rows at (438,544), `skipped: []`,
  no driver exception; pre-arrival rows sit on the clicked active
  pixel (4000,2651) cell (333,294). Session 1's sampler was also
  continuous (1281 rows, 322.9 s, gaps []) — its skipped hover/rep
  legs are a camera-geometry delivery failure of the domain
  representative, not a sampler gap.
- No occupancy decode was required or claimed: census shows
  `cg_intersecting: {}` and `doors: []` for asset51, reachable
  active closed=open=660 — the plain feet-entry shape, unlike
  C659/C660. Mask bbox [3648,2645,4031,2943], 78285 active px,
  representative (4028,2645) HIT (census selected_detail domain).
- Rivals at asserted stands (`analysis.json` retry_drive12,
  drive12.py LEG 1 `watch('hover', 8)`): stand asserted before
  every priced leg (asserts_ok initial/hover/repclick; census stand
  (4014,2641) cell (334,293), asserted d=2 per evidence/finish).
  Hover >=8 s watch over the HIT active pixel (4000,2651) from the
  stand outside the mask (stand y=2641 < mask top 2645) — no
  transition (cursor-only refuted). ONE rep click: hero walked onto
  (4000,2651) cell (333,294) inside the mask (sampler rows t≈344 s)
  → `arrived_reverse` (36,60)/(438,544) == packaged `L1_1_e_L1_2`
  anchor (census entry). Session 1 independently fired on a
  distinct active pixel: feet click onto (4014,2650) cell (334,294)
  → same arrival. Two distinct active mask pixels fired natively;
  the feet leg in the retry was not needed (`fire_after_walk_rep`,
  the accepted C657 pattern).

## Judgement on the three assigned questions

1. **Edge-safe HIT-pixel substitution (session-1 delivery-skip
   cured in the retry): acceptable.** The substitution is a
   delivery fix, not a rule change: hover and rep were priced at
   the same screen-inside HIT active pixel (4000,2651), and the
   separating observation is traced position — the sampler shows
   the hero stepped onto that exact active pixel inside the mask
   before the transition, while hover over it from the asserted
   outside-mask stand did not fire. Native activation consuming
   any active mask pixel is corroborated by session 1's feet goal
   (4014,2650) firing on a different active pixel. Limit recorded:
   the exact domain-representative (4028,2645) cursor semantics
   remain untested (never deliverable at the stand camera); the
   bound port rule is feet entry onto an active mask cell, which
   both sessions reproduce, so the untested representative-cursor
   branch cannot change the verdict. Successor censuses must
   pre-price screen-addressability and name the edge-safe HIT
   pixel before load instead of burning a session on it.
2. **Free-center branch-entry generalization
   (`l12_l11_feet_edge` OR-branch at `placed_terminal.py:5337`):
   scope-safe.** The stored goal cell (3618,2641) is walker-free,
   so the blocked-center gate skipped the feet branch entirely — a
   divergence shape unlike C654–C660. Entry is triple-keyed
   (level `l1_2` + script `tg_exit_L1_1.scr` + target `L1_1`),
   asset-verified (51, refusal otherwise), door-free, and falls
   through to the unchanged approach fallback if the feet plan
   refuses (`plan=None` path at :5385). No other edge's gate
   changes; controls are green after the final edit and the
   pre-fix RED log proves the pin discriminates.
3. **Remaining divergences asset49 (CG_kuzna) / asset30
   (CG_dvuhet): close now; successor takes the next.** The cycle
   outcome and decision rule were frozen for the ONE census-selected
   edge (later divergences recorded in the screening table,
   explicitly not selected), and that rule is met. Revising
   in-cycle to sweep the remaining edges would append new scope to
   fill surrendered N=5 against the plan's own
   early-review-on-acceptance rule. RE-C662 instead starts
   census-first at tg_exit_L1_2_5/asset49 (endpoint 0 px,
   CG_kuzna/door_kuzna, reachable closed=0/open=7 — 2978 screening,
   to be re-screened through the actual consumers before load),
   then tg_exit_L1_2_3/asset30 (CG_dvuhet/door_dvuhet, closed=0/
   open=7) under the same frozen selection rule, carrying the
   C660 closed-door-control-before-rep leg order with immediate
   message+glass frames.

## Corrections to the 2978 evidence claims

1. **Control-log naming (sharpening; verdict unaffected).** The
   evidence/finish wording "exit_goal 11 OK" rests on
   `test-exit_goal2.log`, not `test-exit_goal.log`: the first log
   (23:17:05) is the retained pre-fix RED (pin FAILED, endpoint
   (3618,2641), no `approach_cells`), the rerun (23:18:37, after the
   23:18:19 `placed_terminal.py` edit) is the GREEN. RED-before-fix
   is therefore retained as a failing-test log, stronger than the
   C660 census-assertion-only RED. Parent reruns the pin and
   controls.
2. **Endpoint active-pixel count.** The bound rule is endpoint-cell
   membership in the native mask cells and `feet_entry_cells`
   (asserted by the pin through the actual consumer); the "6 active
   px" figure for cell (311,310) is evidence-asserted. Membership,
   not the count, carries the verdict.
3. **Cleanup disclosure stands.** Session-1 runner exit 0 with reset
   verified; retry runner FAILED cleanup (reset WinError 2 on a
   dxwnd exports path) is disclosed, with manual recapture (both
   PIDs terminated and verified gone) and a non-empty retained
   pre-begin reset artifact (`prebegin-reset.json`: reset true,
   baseline hashes match). The successor pre-begin gate must
   re-verify disposable cleanliness before its first begin.
4. **Cursor-residual limit (already the house pattern).** As at
   C654–C660, a click-armed-cursor variant (mouse parked at the
   clicked destination) is not separated from pure feet entry;
   the traced walk onto the active pixel is the bound observable.

## Why COMPLETED now, and the successor

Every component of the frozen r1 rule is met on retained artifacts
as narrowed: selection by the frozen census rule; own gate+hit
exact in both sessions; T11 arrival (309,51) under a continuous
owned sampler covering every priced leg of the separating (retry)
session; rivals separate by traced position (hover no-fire at the
asserted stand over a HIT active pixel; rep-click walk onto
(4000,2651) cell (333,294) → arrival (36,60)/(438,544); session-1
feet click onto (4014,2650) → same arrival); port consumer
reproduced under the bound rule (0 px → active mask cell) with
controls green after the final edit. No CG/door precondition
exists on this edge, so boundary (d) cannot fire. Successor
**RE-C662/G2** binds the next screened divergence (asset49
CG_kuzna first), carrying forward: sampler owned through every
priced leg (drive10/drive12 method retained, zero skipped legs),
per-leg asserted-and-enforced stands priced per branch, a
closed-door feet control BEFORE any rep/door-area click with
immediately-captured message+glass frames when a CG precondition
decodes, and pre-priced screen-addressability (edge-safe HIT
pixel named in the census when the domain representative derives
outside the client at the stand camera).

## Carried limits

- Exact domain-representative cursor semantics untested (never
  screen-deliverable at the stand camera; edge-safe HIT pixel
  substituted) — cannot change the feet-entry port rule.
  Internal firing predicate beyond active-mask-pixel entry and
  the exact firing pixel unseparated; click-armed-cursor residual
  as at C654–C660. Transfer beyond asset51 unproven (fix
  edge-flagged asset51 only; free-center branch entry scoped to
  this edge only).
- Retry-runner cleanup FAILED note disclosed (manual recapture +
  retained pre-begin reset artifact); successor pre-begin gate
  re-verifies.
- Parked boundaries unchanged: L25_1 global-map entry at C656
  boundary (d) (exact (1199,1227)-stand replay named there);
  L1_2_10 detour at C653 boundary (a); destination selection
  inside map mode unobserved; POISON_DMG factor branch PARKED per
  C648; sheet-effect mechanism gate parked after C646; 0x20
  status-record branch PARKED per C630; Training cross-record
  stage unobservable per C629; tick tail parked after C631;
  capacity branch PARKED per C627; product-level clock-gated
  template rows PARKED per C633; dark_boiling_blood reopening only
  on an independently verified learned source per C650. G2 remains
  PARTIAL; G4 remains PARTIAL.
- Optimization: no measured bottleneck; the owned-sampler-through-
  every-leg method is retained unchanged for the successor. No
  user assistance required.
