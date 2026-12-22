<!-- re-plan {"cycle_id":"RE-C665","revision":2,"status":"active","type":"investigation+corrective fix: first redo the invalidated PK4 double-click-run probe discriminatingly (fast recorded-interval double-click and watch_arrival settle-after-midload in automation.native_delivery.NativeDelivery, native interval sweep on the 2982 open segment with locked start/direction/endpoint and sampler common-segment speed, verdict-scoped AGENTS.md/skill claim corrections, prep-transit run wiring only on confirmation), then census-select and natively bind the next remaining screened L1_2 pedestrian exit divergence (first candidate tg_exit_L1_2_6.scr/L1_2_6 asset36, CG_supracseno/door_supracseno) through the corrected mechanism with the decoded door/CG precondition separated by a closed-phase feet control before any rep/door-area click and the mechanism-owned sampler continuous through every priced leg including the feet completion, correcting the port exit walk only on a bound divergence, edge-flagged","global_milestone":"G2","baseline_iteration":2983,"review_baseline":2983,"N":6,"latest_review":"reviews/review-RE-C665-r1.md"} -->
# RE-C665/G2 r2 — Сначала исправить недействительный вывод о беге двойным щелчком и преждевременный выход наблюдения прибытия, затем следующий пеший выход из второй местности переписью и живым проходом новым общим механизмом

[Проверка C665 r1](reviews/review-RE-C665-r1.md) · [Пересмотр C665 r1→r2](reviews/archive/RE-C665/revision-r1-to-r2.json) · [C665 r1 final plan](reviews/archive/RE-C665/task-plan-r1.md) · [Проверка C664](reviews/review-RE-C664.md) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py) · [Native delivery](automation/native_delivery.py)

**RE-C665 r1 executed zero starts and is superseded before any iteration
(revise_approach, this revision): independent review verified from code that
RE-C664 start 2982's PK4 verdict — double-click run refuted (96.7 vs
104.4 px/s) — is invalid three times over. `double_click_screen` issued two
`click_settled` calls (default hold 0.35 s) with a 0.3 s pause, so
DOWN→DOWN ≥ 650 ms > HKCU `DoubleClickSpeed` 500 ms (width/height 4 px):
the recognition path under test could not fire. The double leg also ran in
reverse (back to the gate) against the outbound single leg, its mean
admittedly included an arrival-deceleration sample, and speeds came from
1 s polls, not the sampler over a common segment. The actual intervals
were never emitted (only `key1`/`key2`). The same review verified
`watch_arrival` returning `'midload'` on the first hero-absent poll,
mislabelling a successful transition whenever a poll lands in the load
window. r2 therefore inserts ONE corrective start (2984) at the head of
the unchanged census outcome: fix both mechanism defects with recorded
actual intervals, redo PK4 discriminatingly, correct the unconditional
double-click claims already written into AGENTS.md/skill (2982 evidence
untouched; corrective evidence instead), wire run into prep transits only
if confirmed — then the asset36 census resumes at 2985 through the
corrected mechanism. Carried parks unchanged from r1/C664: asset30 at
C663 boundary (d) under its reopening condition; L25_1 GM entry at C656
boundary (d); L1_2_10 interior detour target at C653 boundary (a);
POISON_DMG factor branch PARKED per C648; sheet-effect mechanism gate
parked after C646; 0x20 status-record branch PARKED per C630; Training
cross-record stage unobservable per C629; tick tail parked after C631;
capacity branch PARKED per C627; product-level clock-gated template rows
PARKED per C633; dark_boiling_blood reopening only on an independently
verified learned source per C650. G2 remains PARTIAL; G4 remains PARTIAL.**

## Outcome

One coherent outcome in two unequal parts. **Part A (start 2984,
corrective):** make `NativeDelivery`'s double-click a real double-click
and its arrival watch honest about loads, then re-measure the player
action "double-click the ground to run there" against a single-click
control on the very segment 2982 used, with a pre-registered three-way
decision table; write only the claims the verdict supports. **Part B
(starts 2985–2989, census):** unchanged from r1 — bind the next remaining
screened pedestrian transition out of L1_2 through one interior exit,
selected census-first (first candidate `tg_exit_L1_2_6.scr` -> L1_2_6,
asset36, CG_supracseno/door_supracseno), on the fresh-start ->
trigger_11 route, legs only through the corrected `NativeDelivery`,
port corrected only on a bound divergence, edge-flagged. The r1 plan
text is archived verbatim (`reviews/archive/RE-C665/task-plan-r1.md`);
Part B below restates its selection rule, leg order, decision rule and
boundaries in force for r2 (starts renumbered, review due after 2989).

### Part A — corrective start 2984 (code first, then native, then claims)

**Mechanism fixes (before any native leg; unit-pinned in the same start):**

- `double_click_screen`: short explicit holds (30–60 ms via
  `click_settled(hold=...)` — the settled-click default 0.35 s is NOT
  changed) and a target DOWN→DOWN interval parameter; the delivery event
  emits both clicks' actual `down_at`/`up_at` monotonic timestamps and
  the derived DOWN→DOWN and UP→DOWN intervals. One `place`, same screen
  point for both clicks (DoubleClickWidth/Height are 4 px). Verdicts key
  on recorded intervals, never on parameters.
- `watch_arrival`: a hero-absent poll is non-terminal. Keep polling
  inside the caller's existing seconds budget (no default extension),
  emitting each midload observation; terminate only on (a) grid-match
  poll -> `'arrived'` (the one sound half of the old code, preserved),
  (b) budget exhausted with hero present in a non-target grid ->
  `'no_transition'` with the last grid emitted, (c) budget exhausted
  still absent -> `'midload'` (name preserved; now means
  unresolved-after-full-budget, never success). Retained drivers treat
  any non-`'arrived'` as no-arrival (runs/re-2982/drive15.py), so this
  stays compatible.
- Adjacent, recorded not redesigned: `goto` returns `False` on the first
  hero-absent poll. If a 2984 traversal (or a Part B feet leg) shows this
  firing mid-transition, record it in evidence as the named adjacent
  defect for the census legs' `watch_arrival` usage; do not silently
  rewrite `goto` semantics in 2984.
- Unit pins with a fake pointer/snap (no test currently imports
  `native_delivery`): emitted DOWN→DOWN lands in each target band;
  `watch_arrival` sequences absent→target = arrived,
  absent→other-grid = no_transition, absent-throughout = midload, and no
  path returns arrived without a grid-match poll. Targeted module import
  check; no existing consumer test touches this module.

**Native discriminating experiment (same start, after the fixes):**

- Segment: the 2982 PK4 open ground, re-identified exactly — gate start
  (3354,643) to endpoint (2670,1195) in L1_3, the outbound direction of
  the 2982 single leg. Every measured leg runs this same
  start/direction/endpoint; the camera is panned once before the leg
  series and pinned (snap camera recorded per leg; a leg whose camera
  moves is invalid and recorded, not silently re-panned mid-leg).
  Return-to-start between legs uses unmeasured single-click transport,
  excluded from all speeds. Mechanism sampler continuous through the
  whole series, terminated in-driver.
- Fixed pre-registered sequence (frozen in evidence before the first
  click): single ×3 and doubles at DOWN→DOWN targets ~100/150/200/250 ms
  ×2 each, interleaved, e.g. S, D100, D200, S, D150, D250, S, D100, D250,
  D200, D150 (11 measured legs). Each leg: start asserted within
  tolerance, order issued (single = default settled click; double = fast
  double at the leg's interval, recorded actuals required within
  ±30 ms of band or the leg is recorded off-band and its verdict weight
  named), hero polled by the sampler.
- Speed: from sampler position rows over the **common middle segment**
  (middle 60% of start→endpoint displacement; first/last 20% excluded —
  acceleration/deceleration never enters a speed), plus whole-leg time
  as a secondary. Animation state (frame at leg start + mid-leg) is
  supporting evidence only; it never substitutes for speed.
- **Decision table (fixed before load):**
  - **RUN CONFIRMED at interval I** — both repeats at I show
    middle-segment speed ≥ single median + 20% and ≥ single maximum
    + 10% (singles' spread recorded). Tightening before load is allowed;
    loosening after seeing data is not.
  - **RECOGNISED-NO-ACCELERATION** — no interval confirms, but the second
    click produces a distinct observable response (order restart:
    >0.5 s stop/heading break in the sampler at the second DOWN, or a
    frame/animation change) in ≥2 double legs.
  - **NO-RESPONSE / INCONCLUSIVE** — neither: mechanism-emitted fast
    doubles (recorded DOWN→DOWN in the 70–280 ms band) produce no run in
    this DXWnd runtime. This is an explicit boundary, **not** a
    refutation of human double-click run (game-side receipt timing and
    DXWnd translation are unobserved); reopening = operator human-input
    positive control under the sampler, or a game-side input observer.
  - Delivery failure on both sessions (one materially-changed retry
    maximum, as elsewhere in this cycle) = boundary (c) below; the
    verdict field then records PK4-RETEST NOT OBSERVED with the timing
    defect still standing as the reason 2982 proves nothing.
- **Consequences by verdict:** confirmed at I -> `goto(double=True)`
  enabled with recorded interval I as the double default, permitted in
  Part B **only for prep transits** (gate→arrival, arrival→stand long
  legs; priced hover/rep/door/feet legs stay single), gain = confirmed
  middle-segment speed vs single median, stated in evidence. Not
  confirmed -> double path stays probe-only; no speed claim anywhere.
  Either way the same start lands the verdict-scoped claim corrections:
  AGENTS.md "Double-click does NOT enable run…" bullet and the
  `zlato2re-native-drive-camera-and-sampler` skill corrective section
  are rewritten to the verdict (confirmed: intervals + gain + prep-only
  scope; inconclusive: 2982 refutation invalid on timing, fast retest
  inconclusive in the DXWnd path, human run operator-reported and
  machine-unconfirmed). 2982 evidence is NOT rewritten; findings land in
  corrective evidence (`evidence/rl5-c665-corrective-2984-*.json`
  naming 2982 as superseded on PK4). The foreign unrecorded AGENTS.md
  line and the parent's C664 section are not reverted; only the
  double-click claim lines change.

**2984 kill criteria:** (K1) recorded actual DOWN→DOWN cannot be brought
≤ 280 ms in any emitted double after the fix -> mechanism delivery
boundary, no native verdict, Part B uses single clicks only.
(K2) 2982 segment/start/camera-pin not reproduced (gate snap mismatch,
or camera moves during measured legs) -> boundary (b)-variant: PK4
segment missing observable. (K3) delivery failure on both sessions ->
boundary (c). (K4) any `'arrived'` without a grid-match poll in traces
or unit pins -> watch fix incomplete; the start does not complete until
corrected in-start. If 2984 needs a second start (split code/native),
that contingency consumes Part B starts 2986–2989 accordingly — the
review still lands after 2989; no start is invented and the census is
never silently dropped to pay for it.

### Part B — asset36 census (starts 2985–2989, r1 scope restated)

Bind the next remaining screened pedestrian transition out of L1_2
through one interior exit, selected census-first (first candidate
`tg_exit_L1_2_6.scr` -> L1_2_6, asset36, CG_supracseno/door_supracseno,
catalogued for l1_2 in `replay/placed_terminal.py`; retained 2980
screening: endpoint (1434,2605) 40 active px in endpoint cell,
`feet_entry` false, reachable active closed=6/open=6 — re-screened
through the actual consumers before load, not inherited as proof), on
the fresh-start -> trigger_11 route (arrival control L1_2 (309,51)):
reproduce the candidate mask domain and packaged destination entry,
screen the current `walk_exit_plan` endpoint through the actual
consumers, decode the CG/door layer through the existing consumers with
binding positive controls, and only then spend native starts on the
selected edge. The bound edges asset57/42/39/51/49/23/1 (the eight C664
routes) and the parked asset30 (C663 boundary (d)) are
controls/exclusions, not candidates. If the first candidate shows no
divergence (endpoint already goals a native-free active mask cell under
a bound rule, or no reachable mask), screen the remaining candidates in
this frozen order in the same bundled census leg —
tg_exit_L1_2_10.scr asset45 (retained 2980 screening: endpoint
(2382,2776) 41 active px, `feet_entry` false, CG_reshetka reachable
closed=5/open=5), tg_exit_L1_2_1.scr asset26 (endpoint (1182,580)
78 active px, `feet_entry` false, CG_high reachable closed=7/open=7),
tg_exit_L1_2_2.scr asset33 (endpoint (1098,1732) 90 active px,
`feet_entry` false, CG_rasliny reachable closed=6/open=6) — and select
the first divergence; the selection, its numbers and the frozen rivals
are recorded before any load. Then separate for THIS mask (no transfer
assumed from C654 trigger_11, C655 T23, C657 trigger_1, C658 trigger_57,
C659 trigger_42, C660 trigger_39, C661 trigger_51, C662 trigger_49, C663
asset30, or C664/C665 mechanism legs) the firing rivals: feet entry onto
an active mask pixel (closed-phase and opened-door variants),
sprite-stop at the destination with cursor activation, cursor-only from
a stand outside the mask, and door/CG interaction through the decoded
door layer. Make the port's ordinary exit walk (`walk_exit_plan` for
the selected script from the L1_2 entry (309,51)) goal the bound rule
exactly — planning pure, `door_open` applied only by `walk_exit_go`,
admissibility fail-fast, exact tuple admitted only on a proven
in-process handoff per the C664 substrate — edge-flagged to the
selected edge (feet rule, door rule, or opened-door planning state only
if decode + native legs bound that precondition), with controls intact;
or, if no divergence is bound, pin the current behavior with the
observing regression. One coherent outcome: no prep-only starts (each
native start bundles census confirmation, own gate+hit + trigger_11
arrival controls, priced legs with stands asserted AND enforced per leg
under the mechanism-owned sampler continuous through every priced leg
including any door/feet completion — feet legs are mechanism
`goto`/`watch_arrival` calls priced in-driver unconditionally after the
door branch, never skipped on a frame-proxy verdict); at most two
native sessions per start (one evidence session plus one
delivery-failure retry with a materially changed delivery method, never
a third without new method evidence); runtime scope derives afresh from
AGENTS.md and live STATE at begin (no inherited launch cap, offline
limit or never-foreground precondition). Prep transits may use the
confirmed run double (Part A verdict permitting); priced legs never do.

Native delivery rules for this cycle (C664 mechanism as corrected in
2984): legs run ONLY through `automation.native_delivery.NativeDelivery`;
do not copy gate/snap/pan/click/sampler scaffolding into the run driver
(legs stay in the driver, machinery in the module). Camera first, then
ONE long order: pan the minimap until the final target point is inside
the client rect, then a single click (prep transits: the confirmed
double, if Part A confirmed it); no intermediate waypoints without a
recorded proven-stall reason. Clicks on exit masks target a
walker-free mask cell, never the domain representative pixel blindly
(the rep can sit on blocked decor, 2982 PK2). Progress is observable
state (mechanism polls, now with honest midload handling); a stall (no
movement ≥7 s) re-issues the same order at most once via the mechanism,
then stops and records the attained position. The mechanism owns the
sampler: continuous through every leg, terminated in-driver.

Retained facts the census must reproduce before load (through the actual
consumers `travel.native_trigger_domain` / `native_trigger_point` /
`entry_point`, `walk_exit_plan`, scene walkers — not assumed): the
selected script's packaged asset index, mask bbox/active count,
representative point status, destination entry cell/anchor, feet-goal
cell, and current port endpoint with its active-pixel count and
`feet_entry` flag. If the census-priced stand sits behind a door/CG
layer (as trigger_42/39/49/30 did), decode that layer through the
existing consumers (`tile_grid` CGRP, `door_layer`, `door_triggers`,
sdsc) before load: the decoded layer must pass its binding positive
controls on retained/native-reached points (stand and feet-goal cells
blocked closed / free open, rep cell status, corridor cells free); a
literal control that fails is recorded as a discrepancy, never fitted.
Door state at every door-area click is judged by before/after frames
(message bar + door glass) captured IMMEDIATELY after each leg, before
the message can expire (C660 correction); an empty message bar records
the state as indeterminate, never as proven open or closed (C662/C663
correction: SEF0 + decode + the closed-phase no-entry separation bound
the precondition functionally). When a CG precondition is decoded, the
legs run in the separating order fixed at C661/C662/C663: hover
(cursor-only control), then ONE closed-phase feet-goal control click
from the asserted stand before any rep/door-area click, then ONE
representative click, then the door branch if no entry yet, then ONE
feet click if the door opened without transition (priced in-driver
under the mechanism sampler, not proxy-gated). If the closed-phase feet
control fires, the native rule (mask entry ignoring the closed CG) is
bound directly; if it stops at the mask edge, the rep/door legs carry
the binding. Screen addressability is priced in the census before load
(C661 lesson): if the domain representative (or any priced point)
derives outside the client at the stand camera, name the nearest HIT
active pixel that is screen-inside at that camera and price hover/rep
there in the first session — a delivery substitution recorded in the
census, never a silent swap mid-session. Any extra-plan continuation
click (frame-estimated points included) is priced only with a delivery
receipt, or excluded from the kill/binding evidence as in 2980.

- **Census leg (bundled in the first Part B start, before load).** For
  tg_exit_L1_2_6.scr first, then the remaining candidates in the frozen
  order above only if needed: domain geometry, destination entry, port
  endpoint/active-px/`feet_entry`, MHDR reachability from the (309,51)
  arrival stand, priced stand + feet goal + representative, any door/CG
  layer overlapping the mask (decode + binding controls),
  screen-addressable waypoint route from (309,51) with per-point
  screen-inside checks at the priced stand camera (edge-safe HIT pixel
  named where the domain representative is not deliverable), frozen
  rivals and arrival signature. Selection rule fixed here (two stages,
  mirroring the 2980 census): stage 1 — first candidate (in the order
  above) whose pre-fix port endpoint holds 0 active pixels while a
  native-free active mask cell is reachable on the decoded layers;
  stage 2, only if no candidate passes stage 1 — first candidate not
  already bound by a C654-C662 rule and not the parked asset30, with no
  census error, `feet_entry` false, and a reachable native-free active
  mask cell; recorded either way before load. Bound controls
  asset57/42/39/51/49 must re-verify `feet_entry` true in the fresh
  census.
- **Evidence leg (bundled in the same start).** Standard
  owned-launcher route under standing authorization (verified-window
  gates; no global unlock keys, no security-policy change, no
  elevation); disposable work runtime only. All movement legs go
  through `NativeDelivery` (mechanism `_check` on every click, (pid,
  hwnd) window, mechanism-owned sampler, delivery.jsonl audit). Gates
  in order: reader in situ at the fresh entrance (pos/grid exact,
  retained hit-test == hero pointer) — fail = boundary (b), no drive.
  West walk + trigger_11 transition to the (309,51) arrival control in
  L1_2, sampler continuous and mechanism-owned through every priced leg
  including the door/feet completion (continuity asserted from row
  timestamps; assert failures recorded as branch outcomes, never a
  crash orphaning the sampler; no leg skipped on a frame-proxy verdict)
  — fail = boundary (b). Arrival confirmed through the corrected
  `watch_arrival` (grid-match poll after any midload; a bare midload
  return is never an arrival). Walk to the census stand — fail after
  the retry session = boundary (c). Then, stands asserted and enforced
  within tolerance before each priced leg (door/feet legs priced from
  their own edge stand, not the primary stand; an edge stop after a feet
  walk is recorded as the branch stand with its distance, per the C663
  correction; a rep-click walk-off is re-asserted before the next leg or
  recorded as the branch outcome): hover the representative point >=6 s
  (cursor-only control, distance named, immediate frame); when a CG
  precondition is decoded, ONE feet-goal control click into a
  walker-free active mask cell in the closed phase (immediate pre/post
  frames); ONE click on the representative point (immediate frame); ONE
  feet-goal click into a walker-free active mask cell (if not already
  fired); door branch only if decoded/no-gap and no entry yet: ONE
  click on the decoded door point from the edge stand, watching
  pos/message/door glass >=15 s with immediate frames, a second
  delivery-verified click on the second decoded door point
  (open_at/SDSC) only per the preregistered legs, then ONE additional
  feet click if the door opened without transition. Arrival signature =
  hero pos/grid == packaged entry anchor, sampled continuously
  (in-sampler, not snap-only). Frames at gate/arrival/stand/each priced
  leg/result, captured immediately after the leg. WM_CLOSE; verified
  reset with a **non-empty** retained captured-stdout artifact written
  to its named file.
- **Consumer acceptance leg (same bundled start as the binding).** On a
  bound divergence: `walk_exit_plan` goals the bound cells/point for the
  selected edge only (edge-flagged, asset checked), RED before the fix
  (census endpoint assertion retained; a failing pin log before the fix
  is retained when the fix lands after it), GREEN after; opened-door
  planning state only for an edge whose decode + native legs bound it (a
  native closed-phase feet fire binds plain feet entry, no door state
  applied); the exact tuple joins `WALK_EDGE_DESTINATIONS` only on a
  proven in-process handoff. On no divergence: pin the current
  endpoint/rule with the observing regression. Controls intact:
  `test_exit_goal`, `test_exit_point`, `test_ground_movement`,
  `test_kotar_terminal_checkpoint`. Re-pinning a radius to fit does not
  count.
- **Decision rule (fixed before the first Part B start).** COMPLETED iff
  Part A landed (mechanism fixes unit-pinned; PK4 retest classified by
  the pre-registered table — confirmed with prep-only wiring and gain,
  recognised-no-acceleration, or the inconclusive boundary with its
  reopening named; claims in AGENTS.md/skill match the verdict) AND
  this cycle's own reader gate+hit passes, the trigger_11 arrival
  control (309,51) reproduces under a mechanism-owned sampler covering
  every priced leg including the door/feet completion, any occupancy
  decode passes its binding positive controls (or its failure is
  recorded and the door branch carried the binding), the rivals separate
  by traced position (hover no-fire at the asserted stand; closed-phase
  feet control / representative / feet / door traces with
  asserted-and-enforced stands; transition to the packaged entry anchor
  in the sampler, confirmed by grid-match poll after any midload; door
  state judged by immediately-captured message+glass frames or recorded
  indeterminate with the PORT_ONLY consequence named), AND the
  implicated port consumer is reproduced under the bound rule with
  controls intact. PARTIAL otherwise, with exactly one named boundary
  per part: Part A boundaries (b)-variant segment missing, (c) delivery
  on both sessions, K1 interval-delivery; Part B boundaries (b) reader
  gate or trigger_11 arrival fails after positive controls — missing
  observable = hero grid/hit at the fresh entrance or the (309,51)
  arrival; (c) delivery failure on both sessions (one retry spent),
  including failure to reach the census stand by the census waypoint
  route — missing observable = the priced click traces; (d) door/
  footprint kill: the decoded footprint covers every mask-adjacent cell
  with no door gap (or no active cell is reachable) AND the
  delivery-verified door-area clicks from the edge stand produce no
  transition and no clear door-state change (message + glass immediate
  frames) within 15 s — missing observable = the entry mechanism through
  the door; reopening = a decoded door-object record naming a reachable
  entry cell/pixel not yet clicked natively. The selected edge then
  keeps its prior port behavior (exit-select remains the verified
  route). Review due after 2989 (r2 N=6 exhausted) or earlier on
  acceptance or on the bound park.
- **Pre-begin gate (consumes no start).** Before `begin`, re-read STATE
  mode, STOP, owner and workflow status; executing session must equal
  `session_id` in `runs/opencode-control/owner.json`; verify disposable
  runtime cleanliness with a non-empty retained reset capture (the C661
  retry runner's FAILED cleanup note makes this re-verification
  mandatory, not ceremonial). On mismatch: no begin, no launch, no start
  consumed.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2984 (Part A, bundled): mechanism fixes + unit pins first,
   then the native PK4 discriminating experiment (locked
   start/direction/endpoint, pinned camera, interleaved
   single×3 + double@100/150/200/250 ×2, sampler common-middle-segment
   speed, pre-registered decision table), verdict-driven prep wiring
   and AGENTS.md/skill claim corrections; WM_CLOSE, verified reset
   (non-empty retained captured artifact).
3. Start 2985 (Part B, bundled): census selection + CG/door decode if
   priced, own gate+hit and trigger_11 arrival controls under the
   mechanism-owned sampler covering every priced leg including the
   door/feet completion, asserted-and-enforced-stand
   hover/feet-control/representative(/door)/feet legs via the corrected
   `NativeDelivery` with immediate door-state frames, join and staged
   consumer acceptance under the bound rule (or bound park); WM_CLOSE,
   verified reset (non-empty retained captured artifact).
4. Contingency within N=6 only for the named branches: (i) the single
   delivery-failure retry session on a materially changed delivery
   method (recorded — e.g. denser recomputed waypoints plus per-click
   camera re-derivation — never a blind replay); (ii) a second priced
   stand variant in the same session (edge stop vs outside stand) if the
   first sample cannot distinguish the rivals; (iii) a split
   consumer-acceptance pass if the binding session cannot land the
   correction; (iv) a Part A split-overrun second start (2986) only if
   2984's code/native bundle demonstrably cannot complete in one start —
   census starts shrink accordingly, review still after 2989. No third
   native session per start on any edge, no radius expansion.

## Boundaries

- Non-goals: new PK-style player-knowledge probes beyond the PK4 redo
  (PK3 stays NOT OBSERVED until a proven combat-entry route exists — not
  manufactured here); copied per-cycle driver scaffolding outside
  `NativeDelivery`; generic `WALK_DESTINATIONS` widening; radius
  changes; renames to escape N; rewriting historical evidence (2982
  evidence stands verbatim, superseded on PK4 by corrective evidence);
  claiming DXWnd/game-side double-click receipt from mechanism-emitted
  intervals; push.
- Parks without changes: asset30 C663 boundary (d); L25_1 GM entry C656
  boundary (d); L1_2_10 interior detour C653 boundary (a); POISON_DMG
  C648; sheet-effect C646; 0x20 C630; Training C629; tick tail C631;
  capacity C627; clock-gated rows C633; dark_boiling_blood C650.
- Honesty labels: PORT_ONLY door-opening model where decode+ native legs
  do not bind a native opener; retained facts C654-C665 transfer only
  through this cycle's gates; two reads of one load are not parity;
  double-click run claims scoped to recorded mechanism-emitted intervals
  in this DXWnd runtime (confirmed / recognised-no-acceleration /
  inconclusive — never an unconditional refutation or confirmation
  beyond that scope).
