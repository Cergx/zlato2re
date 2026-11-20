<!-- re-plan {"cycle_id":"RE-C328","revision":1,"status":"active","type":"Destination ground after travel","global_milestone":"G4","baseline_iteration":2206,"review_baseline":2206,"N":3,"latest_review":"reviews/review-RE-C327.md"} -->

# RE-C328 r1 — Walk on the current Journey map after a handoff

## Outcome and accounting

Clear, reachable, unmarked terrain on the installed destination map must
accept a new ground click even if a marker occupied its image coordinate
in the previous scene. The old map must never dispatch an actor or exit.
Reuse the existing earned landings, ground planner and actor consumers.
Retain exact rejection of stale logical actor/exit rows and unsupported
positions. This is a same-panel movement outcome, not a new pathfinder.

Baseline and review baseline 2206. N3; next 2207, review by 2209
before 2210. Durably begin before acquisition or product work.
Ten unique starts maximum, including failed and interrupted work.

## Intended consumer acceptance

1. From the earned l1_3 Journey, use the existing packaged Take to l1_2
   in the same panel. Reuse the retained earned navigation path; if its
   old boxes have no qualifying point, use the existing l1_2 → l1_1
   edge as the one alternate. Compare published old and current map
   geometry in image pixels, and map the chosen current pixel to its
   actual widget offset. Find one point in an old icon box that is in
   bounds, outside every current icon **and caption**, and has a
   reachable ground endpoint distinct from arrival. On the old build
   use the actual widget event to distinguish prior-scene hit refusal
   from a blocked cell, overlap or off-image input. If neither named
   edge supplies a reachable discriminator, record that bounded result,
   not a speculative patch or synthetic scene.
2. At the same destination and qualifying point on the changed build,
   the real left-button event starts and completes a positive-step
   ground route at its existing planned destination endpoint. Record
   starting XY, final XY and one reached event; no stale actor/exit
   dispatch, second handoff, page, or change in carried bracelet/diary.
   Keep the same panel and level. Then use a current actor marker to
   reach the destination offer and consume the offered reply: Priest
   5224/568 in l1_2 or guardian 2237/2238 in l1_1. Check the earned
   progress and distinguish the expected guardian scalar if used.
3. Current icon/caption priority and ambiguity, right-click select-only,
   page/motion gates and existing current-row/proximity checks keep
   their meaning. Use one ordinary unsupported/stale selection or
   blank right-click control showing no travel or ground dispatch;
   retain existing logical-row refusal coverage. The old coordinate
   alone is not a stale row. Update the old post-handoff ground-click
   contract if it expects refusal only because the pixel was an icon
   on the departed map. No new broad guard/fault sweep.

## Dependent work and boundaries

- Inspect `prepare_journey_panel` and `journey_marker_click` together.
  The previous-level box list persists across same-level redraws. C305
  freed it at closure; C312 installed staged destination metadata; the
  current blank-click fallback still consults history. Start with the
  existing C283-path stale-coordinate exercise and actual authored
  producers; do not count the old test's refusal text as reachability.
- Remove obsolete coordinate-only rejection/state once the real
  discriminator is bound. Do not replace it with a timeout, another
  map registry, invisible rectangles, geometry cache, or level-specific
  exception. Retain frame publication, row identity checks, ordinary
  planner, travel and progress producers.
- Use one focused gated consumer scenario and only directly affected
  regressions; background preflight may evaluate geometry but does not
  replace the actual Tk route. For live desktop work require STOP,
  verified ownership, operator-away/idle and live target HWND/PID/
  foreground checks before actions, pumping and capture; guard
  root/Toplevel creation and both sides of any focus transition using
  the authorized window only. Abort on operator activity or foreground
  loss. Keep test results and post-write image hashes for intended
  frames if captured; skipped acceptance is not a pass.
- PORT_ONLY, not native/captured parity, physical input, occupancy,
  pathing/landing recovery, quest advancement or speedup. Preserve
  C327's supported caption actions, not its unacquired evidence.
  No launcher/Load/Restart or test-infrastructure project.
- No user prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION
  fulfilled. Protected/legacy roots read-only; STOP/mode/owner/roles
  unchanged. Early review only on achieved outcome, material
  invalidation, necessary protected-file change or repeated equivalent
  failures with no useful in-plan alternative.

Latest review: `reviews/review-RE-C327.md`. Verify specialist execution,
align STATE and activate `reviews/transitions/RE-C327-to-RE-C328.json`.
The one verified C327 reporter must be acknowledged before begin 2207.
