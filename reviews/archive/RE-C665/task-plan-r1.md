<!-- re-plan {"cycle_id":"RE-C665","revision":1,"status":"active","type":"investigation+conditional fix: census-select the next remaining screened L1_2 pedestrian exit divergence (first candidate tg_exit_L1_2_6.scr/L1_2_6 asset36, CG_supracseno/door_supracseno), drive native legs only through automation.native_delivery.NativeDelivery with camera-first one long order and walker-free mask-cell clicks, bind its firing rule natively on the fresh-start -> trigger_11 route with the decoded door/CG precondition separated by a closed-phase feet control before any rep/door-area click and the mechanism-owned sampler continuous through every priced leg including the feet completion, correct the port exit walk only on a bound divergence, edge-flagged","global_milestone":"G2","baseline_iteration":2983,"review_baseline":2983,"N":6,"latest_review":"reviews/review-RE-C664.md"} -->
# RE-C665/G2 r1 - Следующий оставшийся пеший выход из второй местности: перепись выбирает первую ещё не проверенную маску, живой проход новым общим механизмом и порт по доказанному правилу

[Проверка C664](reviews/review-RE-C664.md) · [C664 closure](reviews/archive/RE-C664/closure.json) · [C664 r2 final plan](reviews/archive/RE-C664/task-plan-r2.md) · [C664 preserved reports](reviews/archive/RE-C664/iteration-reports.md) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py) · [Native delivery](automation/native_delivery.py)

**RE-C664 closed COMPLETED at revision 2 with three counted starts
(2981-2983; three interval starts and seven ceiling starts surrendered
at the early acceptance review): the corrective substrate the r1
census would have built on is fixed — `walk_exit_plan` planning is
pure (exact door snapshot/restore incl. None, plan carries
`door_open`, applied only by `walk_exit_go` at execution; doors +
checkpoint field unchanged on plan/refusal/re-plan), admissibility
is separated and fail-fast in `walk_exit_go` before any walking with
`walk_travel` as backstop, five exact tuples added on bound native
firings for 8/8 in-process handoffs, blocked-mask approach fallback
pinned; one reusable native mechanism (`NativeDelivery`, camera-
first pan + one long order, observable-poll progress with
stall-reissue-once, mechanism-owned continuous sampler, unchanged
OMP-control/(pid,hwnd) input gate) delivered PK1 (gate→T11 arrival
(309,51), ~44 s/1 order vs drive14's reviewer-recomputed 176.32 s/
~10 orders) and PK2's walker-free mask-cell rule (domain rep on
statue decor = no move order, 300 s frozen); PK4 double-click run
refuted (96.6 vs 104.6 px/s recomputed); PK3 combat re-click NOT
OBSERVED (no proven combat-entry route). Confirmed rules only were
written to AGENTS.md/skill at 2983. Carried parks unchanged:
asset30 at C663 boundary (d) under its reopening condition; L25_1
GM entry at C656 boundary (d); L1_2_10 interior detour target at
C653 boundary (a); POISON_DMG factor branch PARKED per C648;
sheet-effect mechanism gate parked after C646; 0x20 status-record
branch PARKED per C630; Training cross-record stage unobservable
per C629; tick tail parked after C631; capacity branch PARKED per
C627; product-level clock-gated template rows PARKED per C633;
dark_boiling_blood reopening only on an independently verified
learned source per C650. G2 remains PARTIAL; G4 remains PARTIAL.**

## Outcome

Bind the next remaining screened pedestrian transition out of L1_2
through one interior exit, selected census-first (first candidate
`tg_exit_L1_2_6.scr` -> L1_2_6, asset36, CG_supracseno/
door_supracseno, catalogued for l1_2 in `replay/placed_terminal.py`;
retained 2980 screening: endpoint (1434,2605) 40 active px in
endpoint cell, `feet_entry` false, reachable active closed=6/open=6
— re-screened through the actual consumers before load, not
inherited as proof), on the fresh-start -> trigger_11 route
(arrival control L1_2 (309,51)): reproduce the candidate mask
domain and packaged destination entry, screen the current
`walk_exit_plan` endpoint through the actual consumers, decode the
CG/door layer through the existing consumers with binding positive
controls, and only then spend native starts on the selected edge.
The bound edges asset57/42/39/51/49/23/1 (the eight C664 routes)
and the parked asset30 (C663 boundary (d)) are controls/exclusions,
not candidates. If the first candidate shows no divergence
(endpoint already goals a native-free active mask cell under a
bound rule, or no reachable mask), screen the remaining candidates
in this frozen order in the same bundled census leg —
tg_exit_L1_2_10.scr asset45 (retained 2980 screening: endpoint
(2382,2776) 41 active px, `feet_entry` false, CG_reshetka reachable
closed=5/open=5), tg_exit_L1_2_1.scr asset26 (endpoint (1182,580)
78 active px, `feet_entry` false, CG_high reachable closed=7/open=7),
tg_exit_L1_2_2.scr asset33 (endpoint (1098,1732) 90 active px,
`feet_entry` false, CG_rasliny reachable closed=6/open=6) — and
select the first divergence; the selection, its numbers and the
frozen rivals are recorded before any load. Then separate for THIS
mask (no transfer assumed from C654 trigger_11, C655 T23, C657
trigger_1, C658 trigger_57, C659 trigger_42, C660 trigger_39, C661
trigger_51, C662 trigger_49, C663 asset30 or C664 mechanism legs)
the firing rivals: feet entry onto an active mask pixel
(closed-phase and opened-door variants), sprite-stop at the
destination with cursor activation, cursor-only from a stand
outside the mask, and door/CG interaction through the decoded door
layer. Make the port's ordinary exit walk (`walk_exit_plan` for the
selected script from the L1_2 entry (309,51)) goal the bound rule
exactly — planning pure, `door_open` applied only by `walk_exit_go`,
admissibility fail-fast, exact tuple admitted only on a proven
in-process handoff per the C664 substrate — edge-flagged to the
selected edge (feet rule, door rule, or opened-door planning state
only if decode + native legs bound that precondition), with
controls intact; or, if no divergence is bound, pin the current
behavior with the observing regression. One coherent outcome: no
prep-only starts (each native start bundles census confirmation,
own gate+hit + trigger_11 arrival controls, priced legs with
stands asserted AND enforced per leg under the mechanism-owned
sampler continuous through every priced leg including any
door/feet completion — feet legs are mechanism `goto`/`watch`
calls priced in-driver unconditionally after the door branch,
never skipped on a frame-proxy verdict, the construction proven
in 2980 and mechanised in 2982); at most two native sessions per
start (one evidence session plus one delivery-failure retry with a
materially changed delivery method, never a third without new
method evidence); runtime scope derives afresh from AGENTS.md and
live STATE at begin (no inherited launch cap, offline limit or
never-foreground precondition).

Native delivery rules for this cycle (C664, confirmed — standing
instructions, not per-cycle scaffolding): legs run ONLY through
`automation.native_delivery.NativeDelivery`; do not copy
gate/snap/pan/click/sampler scaffolding into the run driver (legs
stay in the driver, machinery in the module). Camera first, then
ONE long order: pan the minimap until the final target point is
inside the client rect, then a single click; no intermediate
waypoints without a recorded proven-stall reason. Clicks on exit
masks target a walker-free mask cell, never the domain
representative pixel blindly (the rep can sit on blocked decor,
2982 PK2). Progress is observable state (mechanism polls); a stall
(no movement ≥7 s) re-issues the same order at most once via the
mechanism, then stops and records the attained position. The
mechanism owns the sampler: continuous through every leg,
terminated in-driver. Double-click is not a speed tool (PK4).

Retained facts the census must reproduce before load (through the
actual consumers `travel.native_trigger_domain` /
`native_trigger_point` / `entry_point`, `walk_exit_plan`, scene
walkers — not assumed): the selected script's packaged asset
index, mask bbox/active count, representative point status,
destination entry cell/anchor, feet-goal cell, and current port
endpoint with its active-pixel count and `feet_entry` flag. If the
census-priced stand sits behind a door/CG layer (as
trigger_42/39/49/30 did), decode that layer through the existing
consumers (`tile_grid` CGRP, `door_layer`, `door_triggers`, sdsc)
before load: the decoded layer must pass its binding positive
controls on retained/native-reached points (stand and feet-goal
cells blocked closed / free open, rep cell status, corridor cells
free); a literal control that fails is recorded as a discrepancy,
never fitted. Door state at every door-area click is judged by
before/after frames (message bar + door glass) captured
IMMEDIATELY after each leg, before the message can expire (C660
correction); an empty message bar records the state as
indeterminate, never as proven open or closed (C662/C663
correction: SEF0 + decode + the closed-phase no-entry separation
bound the precondition functionally). When a CG precondition is
decoded, the legs run in the separating order fixed at
C661/C662/C663: hover (cursor-only control), then ONE closed-phase
feet-goal control click from the asserted stand before any
rep/door-area click, then ONE representative click, then the door
branch if no entry yet, then ONE feet click if the door opened
without transition (priced in-driver under the mechanism sampler,
not proxy-gated). If the closed-phase feet control fires, the
native rule (mask entry ignoring the closed CG) is bound
directly; if it stops at the mask edge, the rep/door legs carry
the binding. Screen addressability is priced in the census before
load (C661 lesson): if the domain representative (or any priced
point) derives outside the client at the stand camera, name the
nearest HIT active pixel that is screen-inside at that camera and
price hover/rep there in the first session — a delivery
substitution recorded in the census, never a silent swap
mid-session. Any extra-plan continuation click (frame-estimated
points included) is priced only with a delivery receipt, or
excluded from the kill/binding evidence as in 2980.

- **Census leg (bundled in the first start, before load).** For
  tg_exit_L1_2_6.scr first, then the remaining candidates in the
  frozen order above only if needed: domain geometry, destination
  entry, port endpoint/active-px/`feet_entry`, MHDR reachability
  from the (309,51) arrival stand, priced stand + feet goal +
  representative, any door/CG layer overlapping the mask (decode +
  binding controls), screen-addressable waypoint route from
  (309,51) with per-point screen-inside checks at the priced stand
  camera (edge-safe HIT pixel named where the domain
  representative is not deliverable), frozen rivals and arrival
  signature. Selection rule fixed here (two stages, mirroring the
  2980 census): stage 1 — first candidate (in the order above)
  whose pre-fix port endpoint holds 0 active pixels while a
  native-free active mask cell is reachable on the decoded layers;
  stage 2, only if no candidate passes stage 1 — first candidate
  not already bound by a C654-C662 rule and not the parked
  asset30, with no census error, `feet_entry` false, and a
  reachable native-free active mask cell; recorded either way
  before load. Bound controls asset57/42/39/51/49 must re-verify
  `feet_entry` true in the fresh census.
- **Evidence leg (bundled in the same start).** Standard
  owned-launcher route under standing authorization
  (verified-window gates; no global unlock keys, no
  security-policy change, no elevation); disposable work runtime
  only. All movement legs go through `NativeDelivery` (mechanism
  `_check` on every click, (pid, hwnd) window, mechanism-owned
  sampler, delivery.jsonl audit). Gates in order: reader in situ
  at the fresh entrance (pos/grid exact, retained hit-test == hero
  pointer) — fail = boundary (b), no drive. West walk + trigger_11
  transition to the (309,51) arrival control in L1_2, sampler
  continuous and mechanism-owned through every priced leg
  including the door/feet completion (continuity asserted from
  row timestamps; assert failures recorded as branch outcomes,
  never a crash orphaning the sampler; no leg skipped on a
  frame-proxy verdict) — fail = boundary (b). Walk to the census
  stand — fail after the retry session = boundary (c). Then,
  stands asserted and enforced within tolerance before each priced
  leg (door/feet legs priced from their own edge stand, not the
  primary stand; an edge stop after a feet walk is recorded as the
  branch stand with its distance, per the C663 correction; a
  rep-click walk-off is re-asserted before the next leg or
  recorded as the branch outcome): hover the representative point
  >=6 s (cursor-only control, distance named, immediate frame);
  when a CG precondition is decoded, ONE feet-goal control click
  into a walker-free active mask cell in the closed phase
  (immediate pre/post frames); ONE click on the representative
  point (immediate frame); ONE feet-goal click into a walker-free
  active mask cell (if not already fired); door branch only if
  decoded/no-gap and no entry yet: ONE click on the decoded door
  point from the edge stand, watching pos/message/door glass
  >=15 s with immediate frames, a second delivery-verified click
  on the second decoded door point (open_at/SDSC) only per the
  preregistered legs, then ONE additional feet click if the door
  opened without transition. Arrival signature = hero pos/grid ==
  packaged entry anchor, sampled continuously (in-sampler, not
  snap-only). Frames at gate/arrival/stand/each priced leg/result,
  captured immediately after the leg. WM_CLOSE; verified reset
  with a **non-empty** retained captured-stdout artifact written
  to its named file.
- **Consumer acceptance leg (same bundled start as the binding).**
  On a bound divergence: `walk_exit_plan` goals the bound
  cells/point for the selected edge only (edge-flagged, asset
  checked), RED before the fix (census endpoint assertion
  retained; a failing pin log before the fix is retained when the
  fix lands after it), GREEN after; opened-door planning state
  only for an edge whose decode + native legs bound it (a native
  closed-phase feet fire binds plain feet entry, no door state
  applied); the exact tuple joins `WALK_EDGE_DESTINATIONS` only on
  a proven in-process handoff. On no divergence: pin the current
  endpoint/rule with the observing regression. Controls intact:
  `test_exit_goal`, `test_exit_point`, `test_ground_movement`,
  `test_kotar_terminal_checkpoint`. Re-pinning a radius to fit
  does not count.
- **Decision rule (fixed before the first start).** COMPLETED iff
  this cycle's own reader gate+hit passes, the trigger_11 arrival
  control (309,51) reproduces under a mechanism-owned sampler
  covering every priced leg including the door/feet completion,
  any occupancy decode passes its binding positive controls (or
  its failure is recorded and the door branch carried the binding),
  the rivals separate by traced position (hover no-fire at the
  asserted stand; closed-phase feet control / representative /
  feet / door traces with asserted-and-enforced stands;
  transition to the packaged entry anchor in the sampler; door
  state judged by immediately-captured message+glass frames or
  recorded indeterminate with the PORT_ONLY consequence named),
  AND the implicated port consumer is reproduced under the bound
  rule with controls intact. PARTIAL otherwise, with exactly one
  named boundary: (b) reader gate or trigger_11 arrival fails
  after positive controls — missing observable = hero grid/hit at
  the fresh entrance or the (309,51) arrival; (c) delivery failure
  on both sessions (one retry spent), including failure to reach
  the census stand by the census waypoint route — missing
  observable = the priced click traces; (d) door/footprint kill:
  the decoded footprint covers every mask-adjacent cell with no
  door gap (or no active cell is reachable) AND the
  delivery-verified door-area clicks from the edge stand produce
  no transition and no clear door-state change (message + glass
  immediate frames) within 15 s — missing observable = the entry
  mechanism through the door; reopening = a decoded door-object
  record naming a reachable entry cell/pixel not yet clicked
  natively. The selected edge then keeps its prior port behavior
  (exit-select remains the verified route). Review due after 2989
  (r1 N=6 exhausted) or earlier on acceptance or on the bound park.
- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status; executing session
  must equal `session_id` in `runs/opencode-control/owner.json`;
  verify disposable runtime cleanliness with a non-empty retained
  reset capture (the C661 retry runner's FAILED cleanup note makes
  this re-verification mandatory, not ceremonial). On mismatch:
  no begin, no launch, no start consumed.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2984 (bundled): census selection + CG/door decode if
   priced, own gate+hit and trigger_11 arrival controls under the
   mechanism-owned sampler covering every priced leg including the
   door/feet completion, asserted-and-enforced-stand
   hover/feet-control/representative(/door)/feet legs via
   `NativeDelivery` with immediate door-state frames, join and
   staged consumer acceptance under the bound rule (or bound
   park); WM_CLOSE, verified reset (non-empty retained captured
   artifact).
3. Contingency within N=6 only for the named branches: (i) the
   single delivery-failure retry session on a materially changed
   delivery method (recorded — e.g. denser recomputed waypoints
   plus per-click camera re-derivation — never a blind replay);
   (ii) a second priced stand variant in the same session (edge
   stop vs outside stand) if the first sample cannot distinguish
   the rivals; (iii) a split consumer-acceptance pass if the
   binding session cannot land the correction. No third native
   session per start on this edge, no radius expansion.

## Boundaries

- Non-goals: new PK-style player-knowledge probes (PK3 stays
  NOT OBSERVED until a proven combat-entry route exists — not
  manufactured here); copied per-cycle driver scaffolding outside
  `NativeDelivery`; generic `WALK_DESTINATIONS` widening; radius
  changes; renames to escape N; rewriting historical evidence;
  push.
- Parks without changes: asset30 C663 boundary (d); L25_1 GM
  entry C656 boundary (d); L1_2_10 interior detour C653 boundary
  (a); POISON_DMG C648; sheet-effect C646; 0x20 C630; Training
  C629; tick tail C631; capacity C627; clock-gated rows C633;
  dark_boiling_blood C650.
- Honesty labels: PORT_ONLY door-opening model where decode+
  native legs do not bind a native opener; retained facts
  C654-C664 transfer only through this cycle's gates; two reads
  of one load are not parity.
