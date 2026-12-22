# RE-C662 r1 review — close COMPLETED at revision 1

DISPOSITION: close-completed

Verdict: **COMPLETED rule met as narrowed below. RE-C662 closes
COMPLETED at revision 1 with one counted start (2979 completed;
five interval starts and nine ceiling starts surrendered at this
early acceptance review; review was due after 2984).** The frozen
census rule selected tg_exit_L1_2_5.scr (asset49) first: pre-fix
endpoint (3114,2254) cell (259,250) 0 active px, `feet_entry:
false`, CG_kuzna overlapping the mask with reachable active
closed=0/open=7 (`census.json` screening + `preregistration.json`,
frozen before load; later divergence asset30 CG_dvuhet recorded in
the same screening, not selected). One native session passed its
own gate+hit exact, reproduced the trigger_11 arrival (309,51)
under an owned sampler continuous through the in-driver legs,
refuted cursor-only at the asserted stand, showed a closed-door
feet control with no entry before any rep/door-area click, then —
after rep and two door-area clicks with no transition — entered
the trigger_49 mask on foot, transitioning to the packaged
L1_2_5 entry (49,64) pos (594,580). The edge-flagged asset49 port
fix with opened-door planning for this edge only goals an active
mask cell (endpoint (3138,2245) cell (261,249)). Successor
**RE-C663** takes the next screened divergence,
tg_exit_L1_2_3.scr (asset30, CG_dvuhet). No successor execution in
this dispatch.

## Independently checked (2979)

- Selection discriminates: the unchanged port would not pass — its
  census endpoint (3114,2254) cell (259,250) holds 0 active px with
  `feet_entry: false` (`census.json` selected_detail port_plan,
  `preregistration.json` port_pre_fix), while the fixed endpoint
  (3138,2245) cell (261,249) is an active native mask cell. A stale
  census read cannot fit the changed endpoint: the pin
  `test_exact_l1_2_trigger49_feet_goal_through_open_door`
  (`tests/test_exit_goal.py:137`) asserts asset_index 49, endpoint
  cell in the native mask cells and in `feet_entry_cells`, frozen
  state unchanged — through the actual `walk_exit_plan` consumer
  (`replay/placed_terminal.py:5303` `l12_l125_feet_edge`
  triple-keyed level/script/target, `_feet_asset` 49 at :5358,
  `_feet_door` `door_kuzna` at :5366 with `set_state(..., 1)`
  PORT_ONLY opened-door planning). Retained GREEN logs per
  evidence: exit_goal 12 / exit_point / ground_movement /
  kotar_terminal_checkpoint OK (`runs/test-battery/runs/re-2979/`);
  parent reruns tests.
- Gate+hit exact: `analysis.json` gate hero (3354,643)/(279,71)
  key22, hit id22 exact (evidence `hit_control`); T11 arrival
  (309,51) pos (3714,463) in-driver in `drive13.jsonl`
  (`t11_arrival`, key76). Sampler owned in-driver: 1915 rows,
  483.4 s span, `gaps_over_1s: []`, no driver exception — but its
  scope ends at driver end (correction 1): `arrival_rows: 0` in
  `sampler_drive13`, and `feet2_skipped` (door_proxy_unchanged) is
  recorded in `drive13.jsonl`/`analysis.json` skipped.
- Decode through the existing consumers (`evidence`
  occupancy_decode, `preregistration.json`): CG_kuzna 11 cells
  bbox [260,248,263,251] overlapping 9 mask cells; door_kuzna
  SEF-closed (state 0); door point triple — open trigger T48 at
  (3123,2158), close T47 at (3100,2141), SDSC static_10 at
  (3114,2137). Binding controls pass: feet-goal cell (263,250)
  blocked closed / free open; census stand (3150,2272) cell
  (262,252) free closed, 46.8 px from representative (3166,2228);
  reachable active closed=0 / open=7. Mask bbox
  [3125,2228,3167,2270], 919 active px (census selected_detail).
- Rivals at asserted stands (`analysis.json` asserts/drive13):
  stand asserted d=2 at (3152,2271) after re-approach (initial
  assert d=74 failed, re-approach asserted before every priced
  leg); hover over the representative point >=6 s — no transition
  (cursor-only refuted). ONE closed-door feet control click:
  hero walked to (3116,2289) cell (259,254), no entry. ONE rep
  click after re-approach d=2: no transition, hero stayed at the
  stand. Door click #1 at the SDSC point (3114,2137): no
  transition in 20 s, in-driver door/message crops diff 0.0.
  Continuation (same session, snap-sampled): door click #2 at
  open_at (3123,2158), no transition in 18 s, crops diff 0.0;
  feet click onto (3162,2254) cell (263,250) -> arrival
  (49,64) pos (594,580) == packaged `L1_2_5_e_L1_2` anchor
  (census entry). Route stalls (leg30 d=72, leg42/45 stand
  failures) recovered in-session by minimap pan / re-approach;
  no start was spent on them. The C654→C662 one-exit-per-cycle
  sequence is coherent, not fragmentation: each cycle lands one
  bound player-visible feet entry plus its edge-flagged port fix
  and the next census-screened edge; no prep-only starts recur.

## Judgement on the four assigned questions

1. **Continuation legs snap-sampled only (door#2 + feet):
   acceptable-with-disclosure, scoped (C659 precedent).** The
   in-driver sampler stopped at driver end (`feet2_skipped`,
   proxy-gated), so the arrival is snap-bracketed (c2doorbefore
   stand snap -> door#2 -> c2feetafter arrival snap), not traced
   row-by-row. C659's r2 review accepted exactly this shape
   (manual door/feet legs after sampler termination, snap-
   bracketed, C654 precedent) and closed COMPLETED: the untraced
   firing pixel is a carried limit on the internal predicate, not
   on the player-visible outcome. The discriminating observation
   here is the changed sequence on retained snaps — stand
   (3152,2271) before door#2 -> packaged anchor (594,580)/
   (49,64) after the feet click — which a stale snapshot cannot
   fit (grid/key changed to the destination level entry). The
   sampler defect (feet leg proxy-gated out of the driver) is a
   driver-design correction for the successor, not a verdict
   change: a sampler-traced re-run could only refine the firing
   pixel/opener, which the port does not model.
2. **Door opener attribution unseparated: PORT_ONLY opened-door
   planning acceptable.** Neither door click demonstrably changed
   door state (message bar empty, glass crops diff 0.0 at both
   points, doorway sprite already visually open with an NPC in
   it), and the rep click precedes both — so the opener among
   rep/door#1/door#2 (or a sprite-open/CG-closed split) stays
   unseparated, exactly as disclosed. This is the C659/C660
   shape: the port applies the opened-door state as a disclosed
   PORT_ONLY model, and the player-visible outcome it reproduces
   — ordinary on-foot walk goals an active mask cell behind
   CG_kuzna and transitions to (49,64) — is identical under every
   rival opener. Separating the exact opener pixel cannot change
   this port verdict; it is carried as a limit (correction 2).
3. **Closed-door control "frame-proven closed": sufficient as
   narrowed, wording corrected.** The immediate pre-click frame
   shows an empty message bar — no «Закрытая дверь» text — so the
   frame alone does not prove the door closed. The precondition
   is instead bound functionally by three independent retained
   facts: SEF state 0 (decode), feet-goal cell (263,250) blocked
   closed / free open with reachable closed=0, and the outcome
   separation itself (feet click before any rep/door-area click:
   no entry, hero stopped at (3116,2289); feet click after the
   rep/door clicks: entry to the packaged anchor). The plan's
   decision rule expressly allows door state "recorded
   indeterminate with the PORT_ONLY consequence named", which is
   what the evidence does. Sufficient for the port rule; the
   literal message-text proof remains unretained (correction 2).
4. **Remaining divergence asset30: close now; successor takes
   it.** The cycle outcome and decision rule were frozen for the
   ONE census-selected edge (asset30 recorded in the screening
   table, explicitly not selected), and that rule is met as
   narrowed. Revising in-cycle to sweep asset30 would append new
   scope to fill surrendered N=5 against the plan's own
   early-review-on-acceptance rule (the C660/C661 pattern).
   RE-C663 instead starts census-first at tg_exit_L1_2_3/
   asset30 (CG_dvuhet/door_dvuhet, endpoint (438,1210) 0 active
   px, reachable closed=0/open=7 in the 2979 screening — to be
   re-screened through the actual consumers before load), then
   the remaining catalog order only if it shows no divergence.

## Corrections to the 2979 evidence claims

1. **Sampler scope narrowed.** "T11 arrival under the owned
   sampler" holds for gate/T11/stand/hover/feetclosed/rep/door#1
   (1915 rows, 483.4 s, `gaps_over_1s: []`). The continuation
   door#2/feet legs ran after the in-driver sampler terminated
   and rest on snaps (`sampler_drive13.arrival_rows: 0` is the
   retained proof the arrival is not in the sampler). The
   finish wording "continuation legs snap-sampled disclosed"
   stands; any "continuous through every priced leg" reading is
   withdrawn. Successor drivers must keep the owned sampler
   alive through the feet completion (no proxy-gated skip) or
   record the narrowed scope in presistration.
2. **Door-state wording narrowed.** "Frame-proven closed" is
   withdrawn: message bars are empty in all immediate leg frames
   and glass crops are unchanged (diff 0.0) at both door points;
   the doorway sprite reads visually open before the door
   clicks. The bound statement is: SEF0 + decode + the no-entry
   closed-phase feet control bound the precondition
   functionally; door message/glass state is indeterminate and
   the exact opener (rep vs door#1 vs door#2) is unseparated.
   The `placed_terminal.py:5296` comment already states the
   opener attribution correctly; no code wording change needed.
3. **Endpoint active-pixel count.** The bound rule is
   endpoint-cell membership in the native mask cells and
   `feet_entry_cells` (asserted by the pin through the actual
   consumer); the "106 active px" figure for cell (261,249) is
   evidence-asserted. Membership, not the count, carries the
   verdict.
4. **RED-before-fix is a retained census assertion, not a
   retained failing-test log.** The 0 px endpoint rests on
   `runs/re-2979/census.json` port_plan / `preregistration.json`
   port_pre_fix through the actual consumers; GREEN control logs
   are retained under `runs/test-battery/runs/re-2979/`. Parent
   reruns the pin and controls.

## Why COMPLETED now, and the successor

Every component of the frozen r1 rule is met on retained
artifacts as narrowed: selection by the frozen census rule; own
gate+hit exact; T11 arrival (309,51) under the owned sampler for
the in-driver legs with the continuation snap-bracketed and
disclosed (C659/C654 precedent); CG_kuzna decode binding
controls pass; rivals separate by traced/snap position (hover
no-fire at asserted stand d=2; closed-phase feet control no
entry; rep + door#1/door#2 clicks no transition; feet click into
cell (263,250) -> arrival (49,64)/(594,580)); port consumer
reproduced under the bound rule (0 px -> active mask cell) with
controls green in retained logs. The plan's PARTIAL kill (d) did
not fire: a reachable active cell exists under the decoded open
layer and the feet leg fired after the door-area clicks. No
further start on this edge could change the port verdict — a
sampler-traced walk or an opener-separating click would only
refine the internal predicate (corrections 1–2), which the port
does not model beyond the opened-door planning state. Successor
**RE-C663/G2** binds the next screened divergence (asset30
CG_dvuhet first), carrying forward: sampler owned through every
priced leg including any door/feet completion (the feet leg must
not be proxy-gated out of the driver; if a manual completion is
unavoidable it is presistration-disclosed and snap-bracketed),
per-leg asserted-and-enforced stands priced per branch, the
closed-phase feet control BEFORE any rep/door-area click with
immediately-captured message+glass frames (empty message =
indeterminate, recorded never fitted), and pre-priced
screen-addressability.

## Carried limits

- Exact opener click (rep vs door#1 SDSC vs door#2 open_at),
  exact firing pixel, and the internal predicate beyond
  active-mask entry after the door-phase clicks unseparated
  (corrections 1–2); click-armed-cursor residual as at
  C654–C661 (mouse parked at the clicked destination); transfer
  beyond trigger_49 unproven (fix edge-flagged asset49 only,
  opened-door planning for this edge only).
- Continuation arrival snap-sampled, not sampler-traced
  (`arrival_rows: 0`); doorway sprite visually open while SEF0
  closed — sprite/CG split unseparated.
- RED-before-fix log not retained as a failing-test run (census
  assertion retained; GREEN retained, parent reruns).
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
- Optimization: no measured bottleneck in the port consumer; the
  one operational defect observed is the driver proxy-gating the
  feet leg out of the owned sampler (correction 1) — a bounded
  driver-design fix carried into RE-C663 presistration, not a
  separate infrastructure cycle. No user assistance required.
