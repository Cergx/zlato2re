<!-- re-plan {"cycle_id":"RE-C403","revision":1,"status":"active","type":"Playable L3_3 movement-to-dialogue integration","global_milestone":"G2","baseline_iteration":2431,"review_baseline":2431,"N":3,"latest_review":"reviews/review-RE-C402-r3.md"} -->
# RE-C403 r1 — Walk from the actual L3_3 entry to P333 and play reply4649

## Outcome and accounting

C403 baseline/review baseline2431; next2432, review by2434 (N=3, hard
maximum10 unique starts). No C403 starts yet. C402 is CLOSED PARTIAL at3/10;
its starts2429–2431 and unmet proof tail do not transfer. Verify the C402
transition, activate C403 and acknowledge its one reporter before begin2432,
subject to STOP/ownership/workflow gates.

From the production viewer's actual `L3_3_e_L3_1 (157,38,5)` Player, use
ordinary movement to reach the already pinned `l3_1.p333_shantagist1`
placement at `(173,152)`, open its authored placed page and choose reply4649.
The same viewer must retain earned `podstrekatel_povtor=3.0` and publish
exactly one recorded tribe-relation close. This integrates the reached
destination into play; it does not reopen C402's provenance acceptance.

## Dependent work

1. Reuse `walk_admission._search_path/_goal`, the C402 installed context and
   the C147 P333 anchor. Add only the bounded L3_3 entry-to-person producer
   needed by this route. Refuse wrong level/entry, blocked start, unknown or
   duplicate person, unreachable goal and search limit; retain path, start,
   target, visited and limit. Do not add a general pathfinder or substitute
   a hand-picked start.
2. Wire one production walk/admission control from the current installed
   Player. Execute the returned path through ordinary `Player.step` with a
   blocked recheck and rollback on failure; never assign coordinates or
   teleport. Update proximity from the live Player and open the placed page
   through the existing production placement path. Fix only reached gaps.
3. Verify the intended consumer in the same earned Tk viewer under mocked
   mainloop: C402 onward passage, full ordinary walk, P333 page/reply4649,
   close/effect readout, retained state and clean teardown. Run only the
   changed movement/placement tests and this focused production caller;
   retain a fresh C403 artifact with action, path, page, reply and state
   joins. Do not rerun the C400 matrix or C402 proof tail as a prerequisite.

## Observable acceptance

- The path starts at the exact live C402 entry Player, uses the current
  scene's `Player.blocked` predicate and consists only of legal STEP moves.
  Each accepted step changes the same Player by one lattice step; a forced
  blocked step refuses and restores the pre-step position. The endpoint is
  within the existing placed-dialogue reach of the unique P333 row at
  `(173,152)`. Observers never set Player coordinates or install a scene.
- The production control opens `L3_3.P333_Shantagist1` from that live
  proximity, publishes its packaged initial page including reply4649, and
  the ordinary reply callback returns a `placed_close` carrying exactly one
  `set-tribes-relation` record. No hard-coded page, direct evaluator call or
  synthetic reply bypass satisfies acceptance.
- The same root/title/status identify L3_3 and the placed interaction; the
  old onward action is retired. Committed `3.0`, owner/ledger/request state
  and Player identity remain continuous; evaluated `4.0` is not committed.
  Teardown destroys the root with zero callback errors. The relation is a
  recorded PORT_ONLY effect, not a native world/save mutation.

Review at2434 or earlier only for achieved outcome, material route/scope
invalidations, necessary protected-file change, repeated equivalent failure
without an in-plan alternative, or immediate safety stop. PORT_ONLY only:
no physical input, native launch/UAC, native/captured/graphical parity,
general travel/pathfinding, guessed trigger activation, schema expansion,
quests, commerce or combat. Native T38/provider and C400/C401/C402 proof
tails stay parked. No user action; optimization UNMEASURED. G2/G4 PARTIAL;
`project_complete:false`.
