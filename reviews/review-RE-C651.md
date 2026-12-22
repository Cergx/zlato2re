# RE-C651 r1 review — acceptance met; close COMPLETED, learned fireguard cast bound through real consumer

Verdict: **ACCEPT 2966 as executed and recorded; close RE-C651 COMPLETED at revision 1
with one counted start; five interval starts and nine ceiling starts surrendered at
this early acceptance review.** The r1 decision rule is met exactly: exactly one
eligible entry's debit+effect observables are natively bound (the one fresh cast,
adjacent reads, tooltip/hit-pointer gates) **and** the staged consumer acceptance
passes against the bound values with non-change controls intact. No product change
was needed — the consumer already reproduced the bound observables, which the plan
pre-declared as the C631 shape of acceptance.

## Independent verification (decisive claims re-checked against raw artifacts)

- **Census frozen before load, no fitting.** `runs/re-2966/pre.json` (reviewer
  rechecked: mtime 1797945403 < stage1.jsonl 1797945488; every source hash in
  `pre['hashes']` re-verifies) joined the 78-entry school/AP catalog to slot1's
  C650-bound WORDs [72,563,483,787,152,43] — reviewer counted verdicts directly:
  14 eligible, 9 refused, 2 excluded over the 25 learned entries (53 catalog
  entries carry no verdict). Retained families were each census-checked with the
  capture71 mirror pair ([0,2,80,8,-1], EP 50->45) as positive control: s54/s55
  are separate single-pool watchpoint hits (14026d92 / 14026dbf) without paired
  records, cost/endtoend evidence is mirror-only, and task-ilon-retaliation live*
  are weapon/Space gestures (live6 hero-aim-s3 control refound). No eligible
  paired sample exists in the named families — a claim the freeze sequence
  (census.py writes pre.json with `'x'` before any launch) makes unfittable.
- **The 65->67 selection switch is a recorded native gate, not a fit.** shield.png
  shows Щит ветров (65) with the red line «Требование навыка магии теней: 4»
  against slot1's bound shadow skill 1 (census inputs intel 11 / skill17 1 /
  school skill 1 / scale 1.13, reviewer rechecked in pre.json). No arm or cast was
  attempted for 65. selection.txt (reviewer rechecked mtime 1797945591 < arm.jsonl
  first event 1797945601) records the switch **before arming** to same-school
  learned Огненный щит (67), whose prediction (EP5/AP10, row [5,28,1104,2560],
  zero damage) was already frozen pre-load in `catalog.shad_fireguard.demo`.
  The plan's contingency item 3 (another eligible entry when the census verdict
  changes) is the pre-declared branch this follows.
- **Slot verified by name (native-cast-slot skill).** mirror.png is the positive
  control hover (Зеркало боли, AP10/EP5). fire.png's tooltip reads Огненный щит
  AP10/EP5/+28 fire resistance/10 turns; the late frame firelate.png (the skill's
  one-frame-late rule) shows Огненный щит selected in the right panel with the
  same values. armed.png then shows the purple fireguard icon in the combat
  quick slot labelled **ОД:10** — the discriminating observation against a stale
  65 selection (airshit is AP15/EP9, AC row [29,7,1104,2304]): name, price label
  and record id/amount/duration all name 67, none name 65 or mirror id0.
- **One cast, adjacent debit, exact record.** Timeline census over all 23 run
  labels (reviewer recomputed) shows exactly one `cast` action. one.jsonl:
  hit==placement==278426184 (key2 Земфира, capture71 aim gate), one settled click;
  EP/AP 50/23 in `one-before` -> 45/13 at tag0 (0.476 s from the pre-read), no
  record through tag4 (4.101 s), record [5,28,1104,2560,-1] on Земфира by tag5
  (6.110 s) and still present at settled; LIFE 80/44/99 unchanged throughout.
  Reviewer decoded the bins directly: one-before-1.bin count 0, pools
  (80,50,23) at +0x14f4/+0x14fc; one-5-2.bin count 1, pools (44,86,27), record
  exactly (5,28,1104,2560,-1) at +0x110c; one-5-1.bin pools (80,45,13).
  step.py asserts the bound WORDs, empty Земфира records and LIFE 44 before the
  click and refuses to click unless hit==placement and the pointer is at point.
- **Cleanup/session integrity.** Launcher manifest
  `runs/20261222T131653.530217Z-input-df586a45/manifest.json` sha256 d98b2f4b…
  (reviewer re-hashed; matches evidence): COMPLETED, focused, menu gate 2742
  distinct colors in 17.001 s, interactive 147.564 s, window_closed,
  disposable_reset_after, no cleanup errors; launch.log baseline_hashes_match
  twice. All evidence sha256 entries re-verify (pre.json d12b39c9…, one.jsonl
  b4d50ae6…, fire.png 73243381…, one-5-2.bin b700b021…).
- **Consumer acceptance through the real path.** `test_learned_fireguard_cast`
  (tests/test_combat_sim.py) derives id 67 from the slot1 save via the C650-bound
  `known_spells`, asserts the projection price/row, then runs the **actual
  step_attack** hero->zem (bound pools 50/23, target_energy 86 = Земфира's native
  EP, life 44) asserting pools 45/13, zem record [row], life unchanged, and
  begin_turn recompute to 38 (the native fresh-turn AP read at combatlate —
  an explicit caller value, not a model default). Refusal (EP4 -> only the
  fallback arrow's 12 AP spends) and per-round recompute/EP progression are
  asserted via simulate_battle with the scripted Ilon target **labelled
  model-only** in test and evidence — no native aim, tick or mitigation is
  claimed for those stages. The three scenario_demo dict updates add the
  no-row contract fields (effect_row/side_row/result_flags) and the brick-wall
  row (19,16,0x450,0x200) independently pinned in test_magic_entries; prior
  assertions retained (reviewer read the file). Final logs re-read: combat_sim
  138, magic_entries 27, magic_cost 49, spellbook 4, scenario_demo 9 = 227 OK.
  A stale-output or field-permuted reading would have to coincide on the frozen
  catalog, the tooltip/price-label frames, the adjacent debit and the raw
  record bytes simultaneously.

## Limits stated plainly

- **The 15 AP before aim is unassigned and not charged to the cast.** AP reads
  38 at firelate (book open) and 23 at armed (after the arm click at 768,722
  exits the book). The bound spell price is isolated by the adjacent pre-click
  read (50/23 -> 45/13) plus the quick-slot ОД:10 label plus the frozen
  prediction — three discriminators against reading 38->13 as the price. The
  same excess shape exists in capture71's first cast (clean second cast in
  capture72); that is correlation for an arm-step overhead, not a bound cause,
  and the evidence claims none.
- **Append latency is a timing limit.** Natively the record appears between
  4.101 s and 6.110 s after the click; step_attack appends within the action.
  Fields, target and pools are exact; wall-clock staging inside a round is not
  modeled and not claimed.
- **One cast, one hero/state/target.** Земфира aim is native; the Ilon scripted
  continuation is model-only. No live second cast, tick decay or expiry was
  observed, and the +28 FIRE_RES downstream mitigation (does incoming fire
  damage drop?) is unobserved — no native fire source against the buffed ally
  exists in the supported Training scene.
- 65 is refuted **for slot1 only** (skill gate). Native UI slot order is not
  claimed; only tooltip-verified slots were used.

## Why close COMPLETED, not revise

The decision rule was fixed before the first start and is met on the first
start. Everything still open (live tick/expiry, downstream mitigation, 65 on
another hero, the 15 AP cause) is a different sample or a different outcome —
continuing in-cycle on them without a new discriminator for the bound cast
would be exactly the successive test-only revision pattern the workflow
forbids. Successor comparison: (i) another learned spell through the same
consumer (13 eligible entry names remain) — rejected: repetition of the C651
shape with diminishing information; the consumer is now pinned for a damage
arm (C647), a refusal path and a buff-append arm (this cycle); (ii) downstream
FIRE_RES mitigation — rejected: no supported native route delivers fire damage
to the buffed ally, so no distinguishing observation exists today; (iii) live
tick/expiry continuation of this cast — rejected as successor (same outcome;
recorded as a branch if a future consumer needs it); (iv) global-map transfer
L25_1->L1_2_10 — rejected for now: destination selection on the map is
unobserved and the prior slot6 attempt timed out at 1800 s without reaching
the load (board-deferred, no bounded route named); (v) **wounded rest healing**
— chosen: a distinct player action on the playable spine, a proven Dec-12
route (experimental-rest joins + guardhouse formula points), a named real
consumer whose rest print is still labelled PORT_ONLY (kotar_terminal ->
LifeRegen), and pre-registerable rivals (preserved-credit vs rest-quantized
ticks) that one clean native measurement discriminates.

## Successor RE-C652/G2 (distinct deliverable)

One coherent outcome: bind idle-control vs rest healing on one wounded native
actor in a restable zone (census of the Dec-12 joins first; predictions
pre-registered from the bound sheet before any load) and land the staged pin
through the kotar_terminal rest consumer, or park on the named boundary.
N=6 (workflow default; expected 1–2 starts, contingencies are the second
duration, the slot4 guardhouse pivot and a per-tick trace branch), review
baseline 2966, first start 2967. G4 remains PARTIAL. Carried parked boundaries
unchanged (POISON_DMG per C648; sheet-effect gate per C646; 0x20 branch per
C630; Training cross-record stage per C629; tick tail after C631; trigger_11
per C628; capacity branch per C627; clock-gated rows per C633; boiling_blood
reopening only on an independently verified learned source per C650). Optional
user help is not required; UA-C023-ATTACH remains deferred.

## Optimization

One 147.564 s interactive session carried census selection, the skill-gate
switch, arming and the single cast — no repeated launch per candidate, and the
selection correction cost zero starts (in-session, pre-arm). The offline
check.py re-join from raw dumps passed in the run. No speculative optimization
is proposed; the demonstrated bottleneck of recent cycles (delivery/focus) is
already resolved by the standard foreground-allowed route measured in 2965/2966.
