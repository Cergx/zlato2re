<!-- re-plan {"cycle_id":"RE-C654","revision":1,"status":"active","type":"investigation+conditional fix: reopen the trigger_11 pedestrian edge L1_3 -> L1_2 under C628's stated reader condition (now met by C653) - census-first offline geometry and screen-addressable waypoint route, pre-registered feet/sprite-frame/cursor rivals, in-situ reader gate at the fresh entrance, at most two native sessions, ordinary-exit-walk fix only on the bound rule","global_milestone":"G2","baseline_iteration":2968,"review_baseline":2968,"N":6,"latest_review":"reviews/review-RE-C653.md"} -->
# RE-C654/G2 r1 - Пеший переход L1_3 → L1_2 через trigger_11: переоткрытие по выполненному условию C628 с доказанным читателем позиции

[Review C653](reviews/review-RE-C653.md) · [C653 closure](reviews/archive/RE-C653/closure.json) · [C653 r1 final plan](reviews/archive/RE-C653/task-plan-r1.md) · [C653 reports](reviews/archive/RE-C653/iteration-reports.md) · [2968 walk evidence](evidence/rl5-c653-walk2968-20261222.json) · [C628 closure](reviews/archive/RE-C628/closure.json) · [C628 r1 final plan](reviews/archive/RE-C628/task-plan-r1.md) · [Exit-goal tests](tests/test_exit_goal.py) · [Travelling exits](replay/travel.py)

**RE-C653 closed PARTIAL at revision 1 (one counted start 2968; five interval
starts and nine ceiling starts surrendered at the early boundary review):
the snapshot position reader was proven in situ in L1_2_10 (grid == saved
cell, cell_px 12×9 exact, hit-test == hero pointer; settled-click delivery
traced (36,65)->(58,66) as an unregistered method control, endpoint +1
overshoot recorded unfitted), but every detour target of the pre-registered
terrain model is a south-exterior cell projecting into void at every
attained camera (pan ceiling y=255), and complete [-60,60] scans from both
starts leave zero interior detour targets — boundary (a) after both named
branches, no product change. That reader proof is exactly the reopening
condition C628 stated for the trigger_11 pedestrian edge ("reopening only
on a bound actor-position reader proven for another consumer", repeated
C629–C632 and in the G2 ledger), so this cycle reopens that edge instead
of sampling another walk area (same consumer, sample change — compared
and rejected in the C653 review, together with the global-map transfer
(unobserved destination selection, prior 1800 s timeout), the priest
trade-purchase save (placed_checkpoint schema sprawl) and further
rest/cast samples). Carried parked boundaries unchanged: POISON_DMG
factor branch PARKED per C648; sheet-effect mechanism gate parked per
C646; 0x20 status-record branch PARKED per C630; Training cross-record
stage unobservable per C629; tick tail parked after C631; capacity branch
PARKED per C627; product-level clock-gated template rows PARKED per C633;
dark_boiling_blood reopening only on an independently verified learned
source per C650. G2 remains PARTIAL; G4 remains PARTIAL.**

## Outcome

Bind the ordinary pedestrian transition L1_3 -> L1_2 through trigger_11
(`tg_exit_L1_2.scr`) natively — feet walkability and the cursor activation
domain discriminated by traced positions — and make the port's ordinary
exit walk use the bound rule at its implicated site with the fresh-start
consumer route green; or prove the named boundary and re-park the edge
with exit-select remaining the verified port route. One coherent outcome:
census and pre-registration bundled in the first start before any native
westward click; no prep-only starts (each start bundles census/
pre-registration, the measurement or retained join, and consumer
acceptance, or the bound park); at most two native sessions on this edge
in this cycle (one discriminating session plus one delivery-failure
retry, never a third without new method evidence); no radius expansion,
no active-anchor connection beyond the bound rule, no runtime-mask
adoption, no imported occupancy samples.

Retained points the census must reproduce or refute (C248/C249/C628):
TDSC tuple (5,11,-1,2933,21,`L1_3_T11_exit_to_L1_2`); second word 11
selects `levels\pack\l1_3\bitmaps\triggers\trigger_11.csx` (72×97, origin
(-1,2933), active bbox [0,2935,69,3027], 4565 active pixels); port
void-mask reachable search from the fresh entrance (3354,643) covers 2652
positions, none inside the mask frame or its 480 px neighbourhood, nearest
reachable (2670,1195) at 3145 px / 103 CLI steps; 891 positions there pass
the footprint test; all 33 active 12 px-lattice points are blocked for the
sprite-frame `Player.blocked` (mask ends x=69, frame rule needs x>=73).
Native fresh-start route is proven (new character, Kotar intro by digit
keys, free movement by ground clicks, C628); earlier west-arch clicks at
(70,605)/(45,600)/(120,575) in the Gryn first-entry work are unconfirmed
attempts, not evidence.

- **Census leg (first start, before any native click).** (i) Independently
  reproduce the offline geometry above from the packaged L1_3 mask/scene
  through the actual consumers (`travel.native_trigger_domain` /
  `native_trigger_point`, `scene_render.Player.blocked`, the retained
  board geometry) and record agreements/differences numerically.
  (ii) Name a concrete waypoint route from the fresh entrance toward the
  west end (office->arch->corridor retained route as starting point),
  where every click point is screen-derivable from the live snapshot
  camera/viewport with exact integer `cell_px` at attainable cameras —
  the C653 lesson: a target that projects into void/HUD delivers nothing,
  so addressability is checked on retained frames/derivation before any
  session is spent. (iii) Join both consumers: the ordinary exit walk
  (`placed_terminal.walk_exit_plan` / `native_trigger_*`) whose site a
  bound divergence would implicate, and exit-select (verified route via
  active point (28,2935) to `L1_2_e_L1_3` — non-change control, unchanged
  in every branch). (iv) Reader positive controls: the slot6 retained
  trace (C653 census) and the C653 in-situ proof; state what they do not
  discriminate (fresh-entrance grid/hit in L1_3 is this cycle's own gate).
- **Pre-registration (before any westward click).** Rivals, each predicting
  the furthest traced native actor position and the activation outcome:
  (a) **feet walkability** — the native actor on foot enters the mask
  activation domain, so the port sprite-frame rule is wrong at its site;
  (b) **sprite-frame stop** — the native actor also stops at the mask
  frame boundary and transition fires only by cursor activation on the
  mask from the nearest reachable position; (c) **cursor-only domain** —
  activation depends on the cursor mask point, not on feet reach. Rivals
  must differ observably by far more than the C653 arrival quantization
  (endpoint overshoot +1 cell recorded unfitted there; tolerance stated
  numerically here before the session — Chebyshev 1 cell unless the
  census binds tighter, against rivals separated by ~3145 px). Arrival /
  furthest-position tolerance, sampling rate, LoadArea positive control
  (area/owner-registry change proving arrival at `L1_2_e_L1_3`), and the
  named branches are frozen in the preregistration before load.
- **Native measurement leg (same bundled start if census gates pass).**
  Standard owned launcher route under standing authorization (verified-
  window gates; no global unlock keys, no security-policy change, no
  elevation); fresh L1_3 in the disposable work runtime (slot0 staging
  only there and under `runs/<id>/`). Gates in order: reader in situ at
  the fresh entrance (hero grid join found, hit-test at derived anchor ==
  hero pointer, `cell_px` exact) — fail = boundary (b), no westward click.
  Then drive by settled ground clicks along the census-named waypoints,
  each screen point derived from the live snapshot and recorded, position
  sampled at >=1 Hz (snapshot entity pos/grid for the hero key) until the
  west end / furthest position, a bounded timeout recorded in evidence,
  or a named branch fires. Cursor hover/click activation attempts on mask
  active points from the nearest reached position. LoadArea control read
  on any transition. Screen frames at entrance/waypoints/activation for
  visual confirmation. WM_CLOSE; verified reset with the reset output
  retained as a timestamped run artifact (C653 paperwork limit: the
  reset claim must not rest on an asserted flag alone).
- **Consumer acceptance leg (same bundled start as the binding).** Join
  furthest-position and activation observables stage-by-stage against the
  pre-registered rival predictions, then land the staged acceptance
  through the ordinary-exit-walk consumer: `walk_exit_plan` /
  `native_trigger_domain` / `Player.blocked` footprint corrected at the
  single implicated site on a bound divergence, or the bound-domain pin
  replacing the unbound approach-ring assumption if the port already
  matches. RED before any fix through the intended consumer; GREEN after
  with `test_exit_goal`, `test_exit_point`, the placed-terminal fresh
  L1_3 -> L1_2 route, exit-select route, ground-movement and journey-walk
  controls intact (Kotar reward/quest state unchanged unless the dialogue
  was completed on the route). Re-pinning a radius to fit does not count.
- **Decision rule (fixed before the first start).** COMPLETED iff the
  census reproduces the geometry and names an addressable route, the
  reader gate passes in situ, one rival above is discriminated by the
  traced furthest position + activation outcome, AND the ordinary
  (non-exit-select) exit walk is reproduced in the port consumer under
  the bound rule with controls intact. PARTIAL otherwise, with exactly
  one named boundary: (a) census cannot name a screen-addressable
  waypoint route — missing observable = an addressable entrance->west-end
  route (no native session spent beyond the census start); (b) reader
  gate fails at the fresh entrance after the positive controls — missing
  observable = hero grid/hit at the L1_3 fresh entrance; (c) delivery
  failure on both sessions (route not driven or activation unreadable,
  one retry spent) — missing observable = the west-end position trace /
  activation read; (d) rivals stay tied or activation is unreachable
  from every reachable position under the bound feet rule — missing
  observable = a second discriminator (named in the evidence). On (c) or
  (d) the edge is re-parked and the next successor picks a different gap.
- **Pre-begin gate (consumes no start).** Before `begin`, re-read STATE
  mode, STOP, owner and workflow status; executing session must equal
  `session_id` in `runs/opencode-control/owner.json`. On mismatch: no
  begin, no launch, no start consumed. Runtime scope derives afresh from
  AGENTS.md and live STATE; no inherited launch cap, offline limit, or
  never-foreground precondition is carried.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2969 (bundled): offline census (geometry reproduction, waypoint
   route, consumer joins), rival pre-registration, reader gate and — only
   if the census gates pass — the discriminating native session, traced
   furthest position + activation attempts + LoadArea control, join and
   staged consumer acceptance; WM_CLOSE, verified reset (retained).
3. Contingency within N=6 only for the named branches: (i) the single
   delivery-failure retry session (a materially changed delivery method,
   recorded — e.g. camera re-derivation per waypoint — never a blind
   replay); (ii) consumer acceptance of a landed fix. No third native
   session on this edge, no radius expansion.
4. Review due after 2974 (N=6 exhausted) or earlier on acceptance, on a
   bound park, or on material invalidation. Unused ceiling starts are
   surrendered at the close. N=6 is the workflow default for a new
   ordinary interval; census/session/retry/acceptance branches above are
   the bounded reason it is not shortened (expected consumption 1–3).

## Boundaries

- Ordinary exit walk only: exit-select unchanged (non-change control); no
  active-anchor connection beyond the bound rule, no widened activation
  radius, no runtime mask adoption, no imported samples. The earlier
  west-arch clicks (70,605)/(45,600)/(120,575) stay unconfirmed attempts.
- Whether a bound feet rule transfers beyond this trigger is a named
  limit; L1_2_10 ground walking (C653) is not reopened here. Evidence
  labels stay honest: retained offline geometry is decisive only where
  reproduced; the C653 reader proof transfers only through this cycle's
  own in-situ gate.
