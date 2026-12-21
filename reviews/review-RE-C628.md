# Review RE-C628 r1 - offline geometry reproduced and rivals pre-registered, but the native session and its one retry could not bind the actor position, so no rival was discriminated - close RE-C628 PARTIAL (3 of 10 cycle starts used, 7 surrendered), park the trigger_11 edge with exit-select remaining the verified port route, and select RE-C629/G4 for the older-record-removed-while-newer-repacks product tail

**Verdict: ACCEPT 2852-2854 as executed and recorded within their
stated scopes. Decide close_partial: RE-C628 closes PARTIAL at
revision 1 (3 unique starts: 2852 completed, 2853-2854 partial;
no failed, interrupted or unfinished starts; the three
remaining interval starts and the rest of the ceiling - seven
starts in all - are surrendered with the cycle, not
transferred). The r1 plan's own close rule fires verbatim:
"PARTIAL if ... delivery fails after the one retry". 2853 is a
recorded delivery failure (the fresh-start route works end to
end, but without an actor-position reader the west drive
cannot be verified and the mask cannot be mapped to screen
coordinates, so no rival was discriminated and no activation
was attempted) and 2854 spends the plan's one allowed retry
with a self-recorded method failure (differential sampling
while holding LEFT bound a small counter, offset 32 with
values 6/0 at dx 5, not a map position, because the bounds
filter admitted a counter). No rival (a) feet walkability /
(b) sprite-frame stop / (c) cursor-only domain is
discriminated, no activation was attempted, and no port
change landed. Extending the remaining three interval starts
was considered and rejected: the plan allows at most one
retry and never a third native session on this edge, and the
spare starts are reserved for consumer acceptance of a landed
fix (none landed) or that one retry (spent); a revise_approach
that renamed the same edge would escape the plan's park rule.
Per the close rule the trigger_11/tg_exit_L1_2 edge is PARKED
as a named boundary: exit-select remains the verified port
route to L1_2 (active point (28,2935) through
trigger_11.csx reaches L1_2_e_L1_3 in the placed terminal),
the exit is not connected as an active anchor, and the
activation radius is not widened. Successor RE-C629/G4
(N=6, baseline/review baseline 2854) selects a different gap:
the C607-named unobserved product tail of live status-record
aging (older record removed while the newer one repacks).
G2 stays PARTIAL. The G3 capacity branch stays
PARKED. No user action required.**

This is the early review on the boundary the r1 plan names
("Review on acceptance or boundary; in any case after the
sixth start (2857)"), taken after three starts because the
boundary outcome is already established by the spent retry
and the remaining starts have no planned work that could
change the verdict.

## What is actually achieved (2852-2854)

- Offline geometry reproduced exactly (2852, completed, no
  load): an independent script (levels.pak L1_3 scene as
  `load_destination_scene`, 8-dir BFS at 12 px under
  `Player.blocked` from the fresh entrance (3354,643)) reaches
  2652 positions, none inside the trigger_11 mask frame
  (rectangle -1,2933 72x96; active bbox 0,2935..69,3027) nor
  its 480 px neighbourhood; nearest reachable is (2670,1195)
  at 3145 px; 0 active points pass the sprite-frame footprint
  (x-73 < 0 at the west edge). These decisive facts match the
  retained board geometry exactly. Two auxiliary counts
  differ from the retained text (34 vs 33 lattice active
  points; 1751 vs 891 free positions) as lattice/neighbourhood
  definition variants; neither changes the decisive facts and
  both are recorded in the evidence, not smoothed over. The
  three rivals are pre-registered in
  `runs/re-2852/preregistration.json` before any load, each
  predicting the furthest native actor position and the
  activation outcome: (a) feet walkability - the native actor
  enters the domain (furthest x < 72) and the transition fires
  on foot, so the port's sprite-frame rule is wrong at its
  implicated site; (b) sprite-frame stop - the native actor
  also stops at x >= 73 and only cursor activation on the
  mask from the nearest reachable position fires; (c)
  cursor-only domain - activation depends purely on the
  cursor mask point, not on feet reach. Offline port facts
  (2852): the activation domain is a client-map-pixel point
  test independent of the Player anchor, and the port walk
  uses the void-mask contract, not the native collision
  bitfield.
- Native session 1 (2853, partial, DELIVERY FAILURE): the
  fresh-start route is verified end to end in the disposable
  work runtime - Играть starts a new character (Вертас level
  1, 10 points), the checkmark accepts, the Kotar intro in
  the L1_3 office is answered by DIGIT keys (mouse clicks on
  reply text did not advance it), and after the dialogue
  ground clicks visibly move the hero (camera static in the
  room, minimap dot tracks him); one click at (620,260)
  opened an office container (money 68 and 1000) by mistake,
  recorded as a real side effect, not hidden. But the read
  failed on delivery: no actor-position reader exists in the
  existing machinery, so the west drive cannot be verified
  and the mask point cannot be mapped to screen coordinates
  without the actor projection; no rival was discriminated,
  no activation was attempted, and there is no LoadArea
  positive control. The recorded retry method was to bind
  the position fields at load by scanning the actor record
  for the known spawn pair (3354,643). Runner reset verified
  (baseline_hashes_match true).
- Native retry (2854, partial, retry spent): the 2853 game
  (PID 12224) was still open after the runner hold, so it was
  driven directly with no relaunch - person row located via
  the world table, 0x800-byte window sampled (217 samples),
  LEFT held 0.8 s, windows diffed. The chosen pair (offset
  32) changed by 5 per LEFT hold with values around 6/0 - a
  counter or timer, not a map coordinate - and no candidate
  pair matched a plausible hero position trajectory, so the
  position-binding criterion failed. This is recorded as a
  method failure, not a positive: the differential method is
  self-controlled in design (the pair must move with the held
  direction) but its bounds filter admitted the counter. No
  drive with feedback and no activation attempt; the plan's
  retry is spent. Cleanup: WM_CLOSE closed the one GX-Class
  window and the process exited; a leftover owned runtime
  process (19612) expired before reset; final reset reports
  baseline_hashes_match true, external_writes false. Trap
  recorded: `tasklist //FI` through bash showed nothing while
  the same command via a Python subprocess listed the
  process - conclude absence only after checking both forms.
  No port change in this cycle.

## Corrections and fragmentation assessment

- No prior claim is corrected this cycle; the two auxiliary
  count differences in 2852 (34 vs 33; 1751 vs 891) are
  recorded against the retained board text without changing
  any decisive fact, and the board row should be read with
  the 2852 evidence beside it.
- Fragmentation: C628 is one bounded native-comparison
  attempt, not a chain extension. Its single offline start
  reproduced the geometry and pre-registered discriminating
  rivals before any load was spent; the two native starts
  are the plan's session plus its one delivery-failure retry,
  and the retry's method failure is diagnosed in its own
  evidence (bounds filter admitted a counter; a future
  binding would need map-scale deltas in two directions).
  The edge now stops at its named boundary under its own
  pre-registered rule, and the successor moves to a different
  gap (G4 status-record aging), so the pattern does not
  repeat on this edge.

## What is NOT established (labels)

- Offline/calculated (port rules over packaged data, 2852):
  2652 reachable positions from (3354,643) under the port's
  void-mask walk, none inside the trigger_11 mask frame or
  its 480 px neighbourhood, nearest (2670,1195) at 3145 px,
  0 active points passing the sprite-frame footprint; the
  port activation domain is a map-pixel point test whose
  Player anchor can never reach it.
- Native (captured observation, fresh L1_3 new-character
  context only, 2853): the startup route Играть -> character
  creation -> Kotar intro answered by digit keys -> free
  movement by ground clicks, with visible hero movement and
  minimap tracking. This verifies input delivery on the
  route; it is NOT evidence for or against any of rivals
  (a)/(b)/(c).
- Unobserved / unsupported: native feet walkability at the
  west arch, the furthest native actor position, the cursor
  activation condition, and any LoadArea transition on foot.
  The earlier Gryn first-entry west-arch clicks
  (70,605)/(45,600)/(120,575) remain unconfirmed attempts,
  not evidence. No claim that the native actor can or cannot
  reach the domain is made.
- PORT_ONLY / parked: the port reaches L1_2 from L1_3 only by
  exit-select through the active point (28,2935), the
  verified route; the ordinary pedestrian walk remains
  unbound natively and is not claimed.

## Parked edge and reopening condition

The trigger_11 L1_3 -> L1_2 pedestrian edge is PARKED per
the r1 close rule. It reopens only on a genuinely new
evidence type: a bound actor-position reader proven for
another consumer (e.g. the spawn-pair scan at the known
fresh entrance (3354,643) recorded as the intended method in
2853, validated by map-scale deltas in two directions - the
criterion 2854's executed differential method failed), or an
equivalent native projection read obtained independently of
this edge. A further differential-sampling retry, another
click route to the west arch, a widened activation radius or
an active-anchor connection do not reopen it. No third
native session on this edge under this cycle's successor.

## Successor RE-C629/G4 (baseline/review baseline 2854, N=6)

Product-level live status-record aging: the older live
record removed while the newer one repacks, in the Training
consumer. This is the tail C607 named unobserved ("the older
record's removal while the newer repacks - the hero cannot
survive the extra round at LIFE 15 and both executed retreats
were already distance-maximizing", 2767-2771) and the GLOBAL
ledger still lists under G4 remaining. The tick model itself
is already native-derived and pinned (`tick_timed_durations`
for FUN_1405719c, the corrected 0x20 re-apply walk pinned at
model level in 2765; single-record consumer repack and
removal observed in 2762-2768; save-clock threading in
2766). The missing piece is product-level: two live records
of distinct provenance ages coexisting in the consumer, the
same tick removing the older at expiry while the newer
repacks, and the combined total staying equal to the direct
one-call aggregation through that tick.

1. **Reconcile coverage first (offline, no load).** Map what
   C604-C607 already pin at model level
   (`tests/test_effect_rows.py`, including the mixed-walk
   index dance) and at consumer level (2762-2771 stages in
   `tests/test_skirmish_viewer_path.py`) against the named
   tail, and pre-register the record pair before writing the
   test: durations, flags and packed fields, provenance
   rounds, the hand-computed expected record list and
   combined totals per tick following the documented native
   walk (including the 0x20 branch re-applying to the
   previous record after a 0x10 removal), and the exact
   observable tick stage (cast append, busy stage, or
   post-tick stage) at which removal-plus-repack can be
   asserted. Do not re-pin model-only cases already pinned.
2. **Consumer acceptance (hidden Tk, both sizes).** The
   older record enters through the product Training snapshot
   lifecycle (captured/restored by Training off/on, the
   seeding path 2765 named for a second live record) and the
   newer through a real in-session cast append (the admitted
   cast route of C603/C607). Drive round ticks through the
   consumer (End turn / stepped response) and assert at each
   stage: the live record list with packed fields, the older
   record removed at its expiry tick while the newer repacks
   in the same tick, consumer combined total == direct
   `combined_totals`/`effect_totals` call over the same worn
   rows and records, and busy refusals inert through the
   tick. The assertion stage must not depend on the hero
   surviving an extra NPC response (the C607 blocker): use
   the stepped/busy stages C607 already proved observable, or
   name the stage unobservable and close on that boundary.
3. **Lifecycle pins.** Training off/on preserves the
   surviving record exactly (identity, provenance, packed
   duration) through snapshot restore; a save load, discard
   or snapshot-less Training end clears both records, as
   pinned for one record in C603/C604. No product change if
   the consumer already matches the model.
4. **Defect fix only on shown divergence.** If the consumer
   diverges from the direct model call (tick index dance in
   `replay/effect_rows.tick_timed_durations` or cast/tick
   wiring in the consumer), fix that site pinned by a
   failing-then-passing consumer test at both sizes. No
   formula fits, no radius-style widening of any gate.

Close rule: COMPLETED only if older-removal-while-newer-
repacks is observed in the product consumer at both sizes
with combined==direct at every asserted stage and the
lifecycle pins green. PARTIAL if the removal/repack stage is
structurally unobservable in the consumer (named stage and
reason recorded), or if a second record cannot be carried
through the product snapshot path (named as the boundary).
No retreat-search reruns (C607 exhausted 149 + 816 attempts;
they do not renew this tail), no native session planned
(offline PORT_ONLY; the tick model is already native-derived
— runtime scope derives afresh from AGENTS.md and the live
STATE mode only if a native discriminant becomes necessary
and is separately reviewed). Product-level clock-gated rows
stay a limit unless a castable entry in this route produces
one (C606 pinned them at model level); one admitted save
fixture and the port's one minute per round stay limits.
Early review on acceptance or boundary; unused starts
surrendered. G4 remains PARTIAL after this cycle in every
outcome (connected progression and ending stay open); G2
remains PARTIAL with the trigger_11 edge parked; the
capacity branch stays PARKED per C627; the G3 level leg
stays closed per C623; trigger time, RL_24/P55/Diary (C8)
and the retaliation route stay parked.

## Optimization / operations

No measured bottleneck was demonstrated this interval; the
offline geometry and the two native starts were cheap, and
the cost was measurement delivery, not compute. The
operational lessons are recorded in evidence and applied
here: a position reader is prerequisite infrastructure that
does not exist (recorded 2853), a differential binder must
reject counter-scale deltas by requiring map-scale movement
in two directions (recorded 2854), and process-absence checks
must use the Python subprocess form, not only bash
`tasklist //FI` (recorded 2854). No tooling cycle is
justified: an actor-position reader earns its cycle only
when a named consumer needs it, and RE-C629 (offline) does
not.

## Independent check performed

Read AGENTS.md, docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md
(whole), AUTONOMOUS_RE_STATE.md header through Iteration
2854, AUTONOMOUS_RE_LOOP.md charter opening, AUTONOMOUS_RE_GLOBAL_PLAN.md,
AUTONOMOUS_RE_TASK_PLAN.md RE-C628 r1, AUTONOMOUS_RE_REPORTS.md
(2852-2854), AUTONOMOUS_RE_USER_ACTIONS.md and
reviews/workflow-status.json; ran
`python tools/re_workflow.py status` (RE-C628, review
pending early on the plan's park boundary after three
starts, no reporting pending). Independently re-read all
three evidence files whole (offline-geometry,
native-session-delivery-failure, retry-position-unbound)
and checked the decisive counts (2652 / 0 / 0 / (2670,1195)
at 3145 px / 0 footprint-passing) against their stated
reproduction. For the successor, read the C607 history tail
(older-record removal unobserved; retreat searches exhausted
at 149 + 816 attempts) and the `tick_timed_durations` /
`combined_totals` sites in `replay/effect_rows.py`
statically. No tests, game, debugger or builds run by the
reviewer; the parent runs checks after the owners finish.

## RESULTS_RU content for the reporter (RE-C628)

"RE-C628, starts 2852-2854, closed PARTIAL. Goal: bind the
native pedestrian transition from L1_3 to L1_2 at the west
exit (feet walkability and cursor activation) and fix the
ordinary exit walk only on the bound rule. Concrete result:
offline, an independent recomputation reproduces the retained
geometry exactly - from the fresh entrance the port walk
reaches 2652 positions, none inside the exit mask frame or
its neighbourhood, the nearest 3145 px away - and three rival
predictions were written down before any native load. In the
native game the fresh-start route works (new character, Kotar
introduction answered with digit keys, then free movement),
but the actor position could not be read: the first session
had no position reader, and the one allowed retry mistook a
small counter for a position, so no rival was decided and no
transition was attempted. Main limitation: the ordinary
on-foot exit stays unproven natively and is parked; the port
keeps reaching L1_2 by the verified exit-select route, and
the edge reopens only if an actor-position reader is proven
for another purpose. No new gameplay was added. G2 stays
PARTIAL; successor RE-C629/G4 takes live status-record aging
in the Training consumer. Details: reviews/review-RE-C628.md."
