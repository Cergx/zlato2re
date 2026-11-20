<!-- re-plan {"cycle_id":"RE-C326","revision":1,"status":"active","type":"Map actor click redirects a ground route","global_milestone":"G2","baseline_iteration":2203,"review_baseline":2203,"N":3,"latest_review":"reviews/review-RE-C325.md"} -->

# RE-C326 r1 — Click a current actor to redirect a walk

## Outcome and accounting

On the calculated Journey map, one left-click on a current, unambiguous
actor marker redirects an active ground walk into the existing actor
approach and opens that actor's dialogue. No intermediate Stop or Go
button. Keep the bounded PORT_ONLY admission and existing route policy.

Source: `replay/input_play.py:7231–7348` refuses every marker hit while
MOVING before it reaches the current packaged actor-row check. The
selected-actor Go already supports replacement through
`journey_actor_approach` / `journey_publish_motion`. The current Tk
contract at `tests/test_tk_journey_panel.py:6119–6139` explicitly expects
the earlier map refusal; update only that changed expectation and keep
the exit and other conflicting-action controls.

Baseline/review baseline 2203; N3, next 2204, review by 2206 before 2207.
Durably begin before substantive work. Hard cycle ceiling ten starts.

## Intended consumer acceptance

1. Use the ordinary calculated Journey with a held earned `l1_2` Priest
   context (reuse the supported C294/C291/C316 acquisition and inputs).
   Start a map ground walk; after a rendered step, with ground still
   MOVING and no page open, send a Tk left-click inside the current
   Priest marker from the real image geometry. The old build's existing
   Stop-first refusal is the control. The new build starts the actor
   approach from the last visible Player position with the intended
   Priest selected; the old ground goal is no longer presented as the
   current destination. Verify positive actor movement into page5224 and
   consume offered 568 in the same panel with the carried Kotar reward.
2. Verify the old token is retired once and the actor route advances on
   its own timer, without an extra ground step or page. Use the same
   event to reach one real replacement rejection (initial actor timer
   registration or frame preparation, whichever product boundary is
   retained). It must leave the ground route able to continue and the
   visible ground goal and actor selection unchanged. Retry the same
   marker while ground is still moving; no recovery Stop or reselection.
   One live rejection/retry is enough; do not rebuild the C291/C316
   stale callback evidence matrix.
3. An exit-marker left-click while ground is MOVING is still refused
   without replacing or taking the route. Right-click select-only,
   ordinary Go, and actor→actor/exit→actor marker policy are not
   expanded. Reuse the existing hit ambiguity and current-row checks.

## Dependencies and boundaries

- Bind the ordinary ground and Priest marker event to one concrete
  current scene and sufficient positive steps before editing. Reuse
  the existing actor planner, token/timer and arrival consumer with
  the minimum publication change needed to retire the ground goal.
  Do not add another movement API, movement mode, reader or timer.
- Migrate the old refusal assertion. Run the focused changed behavior
  on the actual Tk surface with visible route/dialogue evidence and
  offered reply consumption; direct planner calls are not acceptance.
  Don't rerun C325 or earlier marker/timer/snapshot proof suites.
- PORT_ONLY generated/invoked Tk, no physical input evidence, native
  occupancy, actor AI or new progression. Protected roots read-only.
  Check STOP/owner/mode; gate current operator-away/foreground/idle for
  root, child, focus, action, pumps and capture effects, including live
  target HWND/PID, abort on operator activity. An attended skip is not a
  pass; continue useful background-safe work where possible.
- Early review only on achieved outcome, materially invalidated route,
  necessary protected-file change, or repeated equivalent failures with
  no useful in-plan alternative. No user prerequisite. UA-C023-ATTACH
  optional/deferred; UA-OMO-VERSION fulfilled. STOP/mode/owner/roles unchanged.

Latest review: `reviews/review-RE-C325.md`. Default verifies the bridge and
transition, aligns STATE and activates; one verified C325 reporter must
be acknowledged before the durable begin of 2204.
