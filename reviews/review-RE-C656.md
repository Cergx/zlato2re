# RE-C656 r2 review — close PARTIAL at revision 2, boundary (d)

Verdict: **2972 as executed stands in its decisive leg, but three of
its evidence claims are corrected below. The pre-registered r2
decision rule fires boundary (d): Step II (inside HIT stand →
deep-class destination click) produced no fire, so the L25_1
global-map entry is re-parked and the l25_1 world-map hook allowance
landed in 2971 stays withdrawn (verified in the current port
consumer). RE-C656 closes PARTIAL at final revision 2 with two
counted starts (2971, 2972); two r2 interval starts and eight
ceiling starts are surrendered at this early boundary review.
Successor RE-C657 takes a distinct deliverable (the reverse T23
pedestrian edge). No successor execution in this dispatch.**

2971's single map opening remains a real single observation
(parchment frame in `runs/re-2971/deep3frame.png`, viewed; snapshot
invariance in `mapsnap.jsonl`), but its predicate is unseparated and
was not reproduced in 2972 under any priced variant. The port no
longer claims it: `walk_globalmap_plan` in `replay/placed_terminal.py`
(re-read) allows only `{'l10_1': 3}` and its docstring records the r2
withdrawal; `tests/test_exit_goal.py` now asserts the L25_1 refusal.
The l10_1/trigger_3 hook is intact in code; exit-select is unchanged.

## Independently checked (2972)

- Census refresh (`runs/re-2972/census.py` → `census.json`, statuses
  re-read): (1086,1219) HIT idx158 local (265,22); Step I dest
  (1150,1219) HIT idx158; Step II dest (1300,1300) HIT idx131;
  (1199,1227) HIT idx158 local (378,30); (1206,1219) and (1085,1199)
  transparent. Domain asset0, origin (821,1197), bbox
  [827,1218,1412,1440], 104557 active — exact as retained.
- Session pid21328: reader gate+hit exact (3714,2470)/(309,274),
  hit == hero pointer retained (`hit1.jsonl`, `drive.jsonl` gate
  event); T23 arrival (39,41) key3 reproduced (drive t23_arrival).
- Sampler continuity **verified independently** from `pos.jsonl`
  timestamps: 2323 rows, max gap 0.256 s overall and 0.252 s inside
  the dwell/Step windows; sampler owned and terminated in-driver
  (`drive5.py`, `sampler_owned_started`/`sampler_terminated_in_driver`).
  The 2971 orphan-sampler weakness is closed.
- Step II priced leg (the decisive leg for boundary (d)): click to
  (1300,1300) issued from HIT stand (1145,1220) (within 5 px of the
  named shallow dest (1150,1219), idx158); sampler rows show the
  hero walking (1145,1220) → (1251,1274) → (1301,1299) within ~3 s,
  then dwelling ~20 s with frame polls `is_map=false` throughout —
  no fire at unchanged pos, no fire on arrival/dwell at the deep
  destination.
- Further priced no-fire variants, same session: ~21 s stationary
  dwell at HIT (1145,1220) after the Step I walk; click on the
  hero's own deep stand (1301,1299) (probe1) stationary, no fire;
  click to (1400,1350) walked the hero to (1399,1355) deeper inside
  the mask, no fire (probe2 snap/frame).
- Consumer: withdrawal read directly in `walk_globalmap_plan`
  (`_gm_assets = {'l10_1': 3}`, asset check unchanged for l10_1) and
  in the rewritten GM test (asserts `PlacedSessionRefused` "exact
  bound GM level" for l25_1). Retained log `test-exit_goal.log`
  shows the post-fix file green (6 tests OK); the RED-before-fix
  step rests on the executor's report (no RED log retained) and
  control counts for exit_point/c475/ground_movement/checkpoint rest
  on executor logs — parent reruns.

## Corrections to the 2972 evidence claims

1. **The dwell control was not on the intended HIT stand.** The
   stand-approach loop ended at hero (1410,400) grid (117,44)
   (attempt distances 119 → 66 → 819 px; the driver had no stand
   assert and proceeded anyway), and `dwell_result` records
   `stand_pos [1410,400]` — outside the GM bbox (y 1218–1440). The
   evidence phrase "dwell >=15 s on HIT stand" is therefore wrong
   for that leg. The valid HIT-dwell evidence is the later ~21 s
   stationary dwell at (1145,1220).
2. **Step I was not issued from a HIT stand.** `stepI_click` records
   hero_pos [1410,400]; `moved_from_stand=820` is measured from that
   wrong stand. Step I's destination arrival at (1145,1220) and its
   dwell no-fire are valid observations, but the A2 variant as designed
   (click a shallow active destination while already standing on an
   active pixel, fire at unchanged pos) was not priced by Step I.
   The pricing that supports boundary (d) rests on Step II, the
   own-stand probe click, and the dwells — all no-fire.
3. **Reset artifact does not support the recorded claim.**
   `runs/re-2972/reset-output-20261222T161521Z.json` is 0 bytes
   (sha256 e3b0c442… = empty-file hash), and `launch.log` retains a
   runner block `FAILED / reset baseline verification failed` (the
   separate `reset:true` block is the pre-launch reset). The
   evidence sentence claiming a captured manual reset with baseline
   true is not supported by the retained file. WM_CLOSE is recorded
   (`close.jsonl`) and the sampler was terminated in-driver; runtime
   cleanliness must be re-verified by the default pre-begin gate
   before any successor start.
4. **2971 fire-click attribution is weaker than recorded.**
   `deep2.png`, `deep3.png` and `deep3frame.png` in `runs/re-2971/`
   are byte-identical (md5 e35e8da5…): the parchment map frame is
   already present in the deep2 frame, before the deep3 click to
   (1300,1300) to which the 2971 evidence attributes the opening.
   The exact 2971 sequence (stand (1199,1227) local (378,30) after a
   click toward (1150,1280), then the (1300,1300) click) was not
   reproduced in 2972; no traced 2972 stand occupied the
   (1199,1227) region.

## Why close PARTIAL (d) now, not an r3 exact-stand replay

The r2 decision rule was fixed before the start: Step II also
no-fire ⇒ boundary (d), missing observable = a further discriminator,
hook allowance withdrawn. Step II was validly priced (above) and
every other priced inside variant also no-fired, converging on
"unreproduced". Correction 1–2 weaken the executor's stated pricing
but do not rescue a bound rule: no priced variant fired, so the
withdrawal — the player-visible correction — stands either way.
An exact-stand replay in r3 would be one more sample on this stalled
edge (2971 fire, 2972 no-fire), and even a reproduced fire would
bind only the entry click; destination selection inside map mode
remains unobserved, so the GM route to L1_2_10 (board deferred item)
gains no deliverable from entry alone. Per the workflow scope rule
the successor takes a distinct deliverable instead. **Reopening
condition for the L25_1 GM entry (named, not scheduled here):** an
exact replay on a verified stand at (1199,1227)±6 px — click toward
(1150,1280), observe, then camera-derived click to (1300,1300) with
the owned sampler running and the stand asserted before each click —
in a future cycle if the global-map route is prioritized.

## Carried limits

- Internal GM firing predicate beyond the priced variants unseparated;
  2971 single fire unexplained (attribution limit above). Destination
  selection inside map mode still unobserved (carried from C656 r1).
- Priced-variant imperfections (corrections 1–2) and the empty reset
  artifact (correction 3) are limits on 2972's evidence, recorded
  here so the park does not rest on the overclaimed legs.
- Parked boundaries unchanged: POISON_DMG factor branch PARKED per
  C648; sheet-effect mechanism gate parked after C646; 0x20
  status-record branch PARKED per C630; Training cross-record stage
  unobservable per C629; tick tail parked after C631; capacity branch
  PARKED per C627; product-level clock-gated template rows PARKED
  per C633; dark_boiling_blood reopening only on an independently
  verified learned source per C650; L1_2_10 detour stays C653
  boundary (a). G2 remains PARTIAL; G4 remains PARTIAL.
- Optimization: no measured bottleneck; the owned-sampler lifecycle
  (in-driver start/stop, timestamp continuity asserted) is retained
  as the method fix for the 2971 orphan sampler. No user assistance
  required.
