# RE-C665 r2 review — CLOSE COMPLETED (PK4 corrective confirmed; census asset36/45/26/33 all bound)

Interval spent exactly: baseline/review_baseline 2983, N=6, starts 2984–2989
(6/6 interval, 6/10 cycle ceiling; four ceiling starts surrendered at this
close). Revision 1 executed zero starts and was superseded-before-iteration
in-cycle (`reviews/review-RE-C665-r1.md`); this review closes revision 2.

## Verdict

**Close RE-C665 COMPLETED at revision 2; successor RE-C666/G2** (on-foot
return edges from the four interiors bound in this cycle, with the ordinary
`walk_exit_go` consumer checked for the outbound tuples in the same first
start). Not extend/revise in-cycle: the interval is spent exactly as the
outcome completes — every frozen-order candidate is bound on both sides —
and the remaining questions (reverse-direction masks, the pedestrian
walk-goal consumer, save/resume in walk contexts) are a new player action,
not completion of a candidate left hanging. Not partial: the plan's own
decision rule admits the recorded-indeterminate branch for door state with
its PORT_ONLY consequence named, and the deviations found below narrow the
claims without voiding any admission.

## Evidence check (independently against primary artifacts and consumers)

- **2984 PK4 corrective — discriminating.** Locked gate→west segment,
  interleaved singles ×3 and doubles @100/150/200/250 ms ×2, hero at rest
  each trial, continuous 0.1 s sampler. Recorded actual DOWN→DOWN
  101.5–251.9 ms (not parameters); common-middle-60% speeds single
  104.1–105.3 px/s vs every double repeat 205.3–210.2 px/s; leave→arrive
  8.21 s vs 4.15 s. A stale or misattributed read would not produce the
  interval-ordered recorded actuals with both repeats over the threshold;
  the 2982 refutation's triple flaw (≥650 ms DOWN→DOWN vs HKCU 500 ms,
  reverse-direction leg, decel sample in the mean) is withdrawn, 2982
  evidence untouched. Mechanism verified in code:
  `double_click_screen` emits actual down/up + `down_down_ms`/`up_down_ms`
  (automation/native_delivery.py:156-189); `goto(run_interval_ms=…)` wires
  run for prep routes only (:242-249); `watch_arrival` settles after
  midload inside its budget. Limits stand as recorded: one locked segment,
  game-side double-click receipt unobserved, flags (66) do not discriminate
  walk/run.
- **2985 asset36 — honest partial inside the cycle.** Carrier confirmed via
  anchor-offset click (hero anchor lands ~+7 px east of click); inactive
  mask pixel (34,3016) inert; door-cell attained, transition not observed
  before runner expiry; no admission made. Two durable corrections:
  EntryPoint x/y are **cell** coordinates (L1_2_6 entry cell (83,77), not
  pixels (6,8)) and activation samples the hero point against the mask.
  This start created no port claim, so its boundary costs the verdict
  nothing.
- **2986–2988 admissions — bound arrivals, narrowed opener claims.**
  Native trips identical in port: asset36 arrival grid (83,77) pos
  (1002,697) (feet1 failed 60 s, deeper feet2 (1448,2620) fired); asset45
  (59,69)/(714,625) on feet1 (2397,2796); asset26 (64,76)/(774,688) on
  feet3 after feet1/feet2 unmoved. Exact tuples verified in
  `WALK_EDGE_DESTINATIONS` (replay/placed_terminal.py:189-195:
  tg_exit_L1_2_6/10/1), geometry parents tl2/tl29/tl19 via SEF packs.
  The admission gate is genuinely exercised by the pins: the tests drive
  `exit-select`, which reaches `walk_travel`, which refuses tuples not in
  `walk_target_supported` (placed_terminal.py:6126-6130, :267-271) — so
  the pins are not vacuous against a missing tuple. Arrival pins green
  with floors 195→196→197→198 (tests/run_all.py:72). **Limits, stated
  plainly:** legs ran sprite-click before feet clicks, so the plan's
  closed-phase feet control before any rep/door-area click and the hover
  control are not recorded for these three edges; every door
  (door_supracseno/reshetka/high) has SEF opened=1 at load and the
  sprite+feet pair is unseparated — no opener attribution is claimed and
  the door model for these edges stays PORT_ONLY. The ordinary pedestrian
  consumer was not pinned for the new tuples: `walk_exit_plan` has no
  feet-edge flag for assets 36/45/26 (generic stored-goal/approach gate,
  placed_terminal.py:5209+), so whether `walk_exit_go` goals an active
  mask pixel or an approach neighbor is unverified — RE-C666's first
  start must reproduce it through the actual consumer before any fix or
  claim.
- **2989 asset33 — corroboration, weaker continuity.** Pre-existing tuple
  + P570 merchant pin unchanged; native trip fired on aim2 (1096,1737) to
  grid (29,71) pos (354,643), identical to the port handoff. The
  discriminating observation is real: two in-door-cell stands on inactive
  mask pixels ((1086,1748), (1086,1743)) stayed inert across 240 s of
  watches while the active-pixel aim fired — separating hero-point-on-
  active-pixel activation from in-cell/cursor rivals. But the follow-up
  driver ran without restarting the sampler (first driver stopped it), so
  the aim legs rest on delivery snap polls, disclosed in evidence. No new
  port claim rests on this start; the pre-admission was already pinned by
  the merchant checkpoint test. Census frozen order is thereby closed:
  three new admissions + one corroboration.

## Corrections to the recorded scope

The assignment summary is accurate on starts and files, with three
nuances the record must keep: (1) 2985 was a partial/boundary start, not
a trip — the asset36 trip is 2986; (2) asset33's tuple and merchant pin
pre-existed C665, so 2989 corroborates rather than admits; (3) the cycle
bound all four frozen candidates, exceeding the r1/r2 single-edge
outcome without dropping any candidate — the extra edges were paid from
the same N=6, not invented starts.

## Residual risks carried forward (none blocks this close)

1. **Door opener attribution** unseparated on all four edges (sprite-first
   order, SEF starts open, no readable message-bar frame). PORT_ONLY door
   model; RE-C666 legs run the separating order (hover, ONE closed-phase
   feet control before any sprite/rep click, rep, door branch, feet) with
   immediate frames.
2. **EntryPoint-cells semantics**: corrected in 2985 and applied 2986+;
   any prior pixel-read of an EntryPoint elsewhere must be re-verified
   per edge before reuse.
3. **Return edges unexamined**: L1_2_6/L1_2_10/L1_2_1/L1_2_2 → L1_2 on foot
   is RE-C666's outcome.
4. **Save/resume not pinned in walk contexts** for the new arrivals
   (context refuses save: no earned Hero owner; arrival-only pins like
   the town-circuit precedent). Asset33's merchant walk checkpoint remains
   the save/resume control for this family.
5. **Ordinary `walk_exit_go` feet-goal unverified** for assets 36/45/26/33
   (reviewer code read; see above) — RE-C666 first-start consumer check.
6. **2989 sampler gap** disclosed; successor legs keep the mechanism
   sampler continuous through every priced leg or the leg makes no claim.

## Optimization / operations

The one measured gain is real and scoped: run-capable prep transits halve
the locked segment (8.21 s → 4.15 s); prep-only wiring is already the
standing AGENTS.md rule. No speculative optimization is proposed. The
operational lesson worth keeping is continuity discipline: a driver that
stops the sampler between legs silently downgrades its own evidence
(2989) — priced legs now require in-driver sampler ownership asserted
from row timestamps.

## Disposition and successor

Close RE-C665 COMPLETED (revision 2, six counted starts, zero interval
surrendered, four ceiling starts surrendered). RE-C666/G2 (baseline/
review_baseline 2989, N=6, first start 2990) binds the on-foot return
L1_2 interior → L1_2 through NativeDelivery — census-first in frozen
order L1_2_6, L1_2_10, L1_2_1, L1_2_2 — its first start also reproducing
the outbound `walk_exit_go` consumer for the four C665 tuples through the
actual code and fixing only on a shown divergence. Parks carried
unchanged: asset30 (C663 boundary (d), reopening condition unchanged);
L25_1 GM entry (C656 (d)); L1_2_10 ground detour (C653 (a) — distinct
from the L1_2_10 exit edge bound here); POISON_DMG (C648); sheet-effect
gate (C646); 0x20 branch (C630); Training cross-record (C629); tick tail
(C631); capacity (C627); clock-gated rows (C633); dark_boiling_blood
(C650). G2 remains PARTIAL; G4 remains PARTIAL.

No user help required. Unresolved blocker for the close: none.
