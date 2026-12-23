<!-- re-plan {"cycle_id":"RE-C666","revision":1,"status":"active","type":"investigation+gameplay integration: bind the on-foot return pedestrian edges from the four RE-C665 interiors (L1_2_6 asset36, L1_2_10 asset45, L1_2_1 asset26, L1_2_2 asset33) back to L1_2 natively through automation.native_delivery.NativeDelivery, census-first in that frozen order, with the separating leg order (hover, ONE closed-phase feet control before any sprite/rep click, rep, door branch, feet) and mechanism-owned sampler continuous through every priced leg; first start also reproduces the ordinary walk_exit_go consumer for the outbound assets 36/45/26/33 through the actual code and fixes only on a shown divergence; save/resume attempted in a Hero-owner context with the asset33 merchant checkpoint as control","global_milestone":"G2","baseline_iteration":2989,"review_baseline":2989,"N":6,"latest_review":"reviews/review-RE-C665.md"} -->
# RE-C666/G2 — Пеший обратный переход из внутренней местности обратно в город и честная проверка обычного пешего выхода для четырёх выходов прошлого этапа

[Проверка C665](reviews/review-RE-C665.md) · [Закрытие C665](reviews/archive/RE-C665/closure.json) · [C665 r2 final plan](reviews/archive/RE-C665/task-plan-r2.md) · [C665 reports](reviews/archive/RE-C665/iteration-reports.md) · [Проверка C664](reviews/review-RE-C664.md) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py) · [Native delivery](automation/native_delivery.py)

**RE-C665 closed COMPLETED at revision 2 (2984–2989):** the invalidated
2982 PK4 probe was corrected discriminatingly — fast recorded-interval
double-clicks run at 205–210 px/s vs 104–105 px/s single, mechanism fixes
landed and claims corrected — and the frozen L1_2 census closed with
three new exact-tuple admissions (asset36 → L1_2_6, asset45 → L1_2_10,
asset26 → L1_2_1) plus native corroboration of the pre-admitted asset33
→ L1_2_2. Review-carried limits: door opener attribution unseparated on
all four edges (sprite-first legs, SEF doors start open; PORT_ONLY door
model), EntryPoint coordinates are cells (corrected 2985, applied after),
return edges unexamined, save/resume not pinned in the new walk contexts,
the ordinary `walk_exit_go` feet-goal for the new tuples unverified
(generic stored-goal/approach gate), and one disclosed sampler gap in
2989. This successor takes the reverse leg of the same round trip.
Carried parks unchanged: asset30 at C663 boundary (d) under its reopening
condition; L25_1 GM entry at C656 boundary (d); L1_2_10 ground detour at
C653 boundary (a) (distinct from the L1_2_10 exit edge bound in C665);
POISON_DMG per C648; sheet-effect gate after C646; 0x20 branch per C630;
Training cross-record per C629; tick tail after C631; capacity per C627;
clock-gated rows per C633; dark_boiling_blood only on an independently
verified learned source per C650. G2 remains PARTIAL; G4 remains PARTIAL.

## Outcome

One player action: **walk on foot from an L1_2 interior back into L1_2**
(the return leg of the four round trips C665 bound outbound), selected
census-first in the frozen order L1_2_6 (asset36 interior), L1_2_10
(asset45), L1_2_1 (asset26), L1_2_2 (asset33) — the next candidate only
if the earlier one shows no divergence or hits a named boundary. The
first start bundles two things serving that same round trip: (1) the
offline consumer check of the outbound leg — reproduce
`walk_exit_plan`/`walk_exit_go` for tg_exit_L1_2_6/10/1/2.scr through the
actual code (endpoint, active-pixel status, blocked-center/approach
behavior) and, only if the plan goals a non-active approach point while
the bound native rule (hero point on an active mask pixel, 2989) would
not fire there, edge-flag the fix to goal an active mask cell with the
observing pin RED→GREEN and controls intact; if the stored goal already
lands on an active pixel, pin that with the observing regression and
change nothing; (2) the census + native binding of the first qualifying
return edge. Review due after 2995 (N=6) or earlier on acceptance/bound
park; no start is spent on a second return edge once the first binds —
later candidates are contingencies for a no-divergence/boundary branch,
exactly as in C654–C663.

**Census leg (bundled in the first start, before load).** For each
interior in frozen order until the first qualifying divergence: the
reverse exit script from that interior level (catalogued through
`travel` consumers — do not assume the script name), packaged
destination entry into L1_2 (name, **cell** coordinates, direction —
EntryPoint x/y are cells per the 2985 correction), mask
bbox/active count and representative status, MHDR reachability from the
interior arrival cell, the current port endpoint with active-pixel
count and `feet_entry` flag, any door/CG layer overlapping the mask
decoded through the existing consumers with binding positive controls
on retained/native-reached points, and screen-addressability at the
priced stand camera (edge-safe HIT pixel named pre-load where the
representative is not deliverable). Selection rule: first candidate
whose pre-fix port endpoint holds 0 active pixels while a native-free
active mask cell is reachable on the decoded layers; else first
candidate not already bound, with no census error, `feet_entry` false,
and a reachable native-free active mask cell; recorded either way
before load. Bound outbound controls (assets 36/45/26/33 tuples and
their arrival pins) must re-verify green in the same start.

**Evidence leg (bundled in the same start).** Standard owned-launcher
route under standing authorization; runtime scope derives afresh from
AGENTS.md and the live STATE mode at begin (no inherited launch cap,
offline limit or never-foreground precondition). All movement legs only
through `NativeDelivery` (camera first, then ONE long order; prep
transits may use the confirmed run double `run_interval_ms=150`, priced
legs stay single-click; walker-free mask-cell clicks, never the domain
representative blindly; stall ≥7 s re-issues the same order at most
once). Route: fresh load → own gate+hit exact → proven carrier into
L1_2 → outbound trip into the selected interior (the C665 recipe for
that edge, corrected cells) → from the interior arrival cell, priced
stands asserted and enforced per leg under the mechanism-owned sampler
**continuous through every priced leg including the return feet
completion** (a follow-up driver that stops the sampler makes no claim
— the 2989 lesson; continuity asserted from row timestamps; no leg
skipped on a frame-proxy verdict). Legs in the separating order, fixed
here: hover over the priced point ≥6 s (cursor-only control, immediate
frame); ONE closed-phase feet-goal control click into a walker-free
active mask cell **before any sprite/representative/door-area click**
(if a CG precondition is decoded; immediate pre/post frames); ONE
representative click (immediate frame); door branch only if decoded and
no entry yet (ONE decoded door-point click from the edge stand, ≥15 s
watch with immediate message+glass frames; a second click only on the
second decoded door point per the pre-registered legs); then ONE feet
click into a walker-free active mask cell if not already fired, priced
in-driver under the sampler unconditionally after the door branch.
Door state judged only by immediately captured frames; an empty message
bar = indeterminate, never proven open/closed. Arrival signature =
hero pos/grid == packaged L1_2 entry **cell**, in-sampler, confirmed by
grid-match poll after any midload (`watch_arrival`; bare midload is
never arrival). At most two native sessions per start (one evidence +
one delivery-failure retry with a materially changed method). WM_CLOSE;
verified disposable reset with non-empty retained capture.

**Consumer acceptance leg (same bundled start as the binding).** On a
bound return firing: the exact reverse tuple joins
`WALK_EDGE_DESTINATIONS` only on the proven in-process handoff;
`walk_exit_plan` goals the bound rule for that edge only (edge-flagged;
opened-door planning state never — planning stays pure per C664,
`door_open` applied only by `walk_exit_go` and only where decode+native
legs bound the precondition); arrival pin through the actual consumer
(exit-select/walk handoff identical to native cell+pos) with the
return-trip probe RED before the fix when the fix lands after it.
Save/resume: attempt the pin in a context with an earned Hero owner
(the asset33 merchant chained walk is the control family); where the
context refuses save, record the identical refusal as the town-circuit
precedent — arrival-only pin, named limit, not a blocker. Controls
intact: outbound C665 pins (asset36/45/26 arrivals, P570 asset33),
`test_exit_goal`, `test_exit_point`, `test_ground_movement`,
`test_kotar_terminal_checkpoint`. Radius re-pinning does not count.

## Work

1. Pre-begin gate (consumes no start): re-read STATE mode, STOP, owner
   and workflow status; executing session must equal `session_id` in
   `runs/opencode-control/owner.json`; verify disposable cleanliness
   with a non-empty retained reset capture. On mismatch: no begin, no
   launch, no start consumed.
2. Start 2990 (bundled): outbound `walk_exit_go` consumer reproduction
   for assets 36/45/26/33 (fix only on shown divergence) + return-edge
   census (frozen order above) + gate/carrier/interior-arrival controls
   + separating legs + return binding + staged acceptance including
   save/resume attempt; WM_CLOSE, verified reset.
3. Contingencies within N=6 only: (i) next frozen candidate if the
   first shows no divergence or a named boundary; (ii) one
   delivery-failure retry session on a materially changed method;
   (iii) a second priced stand variant in the same session if the first
   sample cannot separate the rivals; (iv) a split consumer-acceptance
   pass if the binding session cannot land the correction. No third
   native session per start on any edge; no radius expansion.

## Decision rule

COMPLETED iff the outbound consumer check is landed as above (fix on
shown divergence with RED→GREEN pin, or active-landing regression with
no change), this cycle's own gate+hit passes, the interior arrival
reproduces under a mechanism-owned sampler covering every priced leg
including the return completion, any occupancy decode passes its
binding positive controls (or its failure is recorded and the door
branch carried the binding), the rivals separate by traced position
(hover no-fire at the asserted stand; closed-phase feet control before
any door-area click where a CG precondition exists; transition to the
packaged L1_2 entry cell in the sampler by grid-match poll), and the
return consumer reproduces the bound rule with controls intact
(save/resume pinned or its identical refusal recorded). PARTIAL
otherwise, with exactly one named boundary: (b) reader gate or carrier/
interior arrival fails after positive controls; (c) delivery failure on
both sessions including sampler-continuity failure (missing observable
= priced click traces); (d) door/footprint kill — decoded footprint
covers every mask-adjacent cell with no door gap (or no active cell
reachable) AND delivery-verified door-area clicks from the edge stand
produce no transition and no clear door-state change within 15 s;
reopening = a decoded door-object record naming a reachable entry
cell/pixel not yet clicked natively. The selected edge then keeps its
prior port behavior.

## Boundaries

- Non-goals: new PK probes beyond mechanisms already confirmed (PK3
  stays NOT OBSERVED until a proven combat-entry route exists);
  copied driver scaffolding outside `NativeDelivery`; generic
  `WALK_DESTINATIONS` widening; radius changes; renames to escape N;
  rewriting historical evidence; claiming a native door opener where
  legs do not separate it (PORT_ONLY label); binding the remaining
  return edges once the first binds (contingencies only).
- Parks without changes: asset30 C663 (d); L25_1 GM entry C656 (d);
  L1_2_10 ground detour C653 (a); POISON_DMG C648; sheet-effect C646;
  0x20 C630; Training C629; tick tail C631; capacity C627; clock-gated
  rows C633; dark_boiling_blood C650.
- Honesty labels: PORT_ONLY door-opening model where decode + native
  legs do not bind a native opener; retained facts C654–C665 transfer
  only through this cycle's gates; two reads of one load are not
  parity; double-click run claims scoped to recorded mechanism-emitted
  intervals in this DXWnd runtime; EntryPoint coordinates are cells.
