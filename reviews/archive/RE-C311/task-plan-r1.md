<!-- re-plan {"cycle_id":"RE-C311","revision":1,"status":"active","type":"Calculated Journey scheduled-exit arrival recovery","global_milestone":"G4","baseline_iteration":2179,"review_baseline":2179,"N":3,"latest_review":"reviews/review-RE-C310-r2-close.md"} -->

# RE-C311 r1 — Recover a scheduled exit when its arrival row read refuses

## Outcome and accounting

Finish the existing scheduled `l1_2 → l1_1` Approach even if its
arrival-time current-exit read fails once. A refused read must leave the
player at the already presented source endpoint and the selected exit
retryable, not in a `MOVING` route with no live timer. The same Approach,
without manual Stop or reselection, must reach playable guardian dialogue.

Baseline and review baseline 2179; N3, first 2180, review by 2182 before
2183. Hard max 10 unique starts; N is not a quota. Latest review:
`reviews/review-RE-C310-r2-close.md`.

## Intended consumer acceptance

1. Use the ordinary calculated Journey and the retained supported earned
   `l1_2` state. Select its actual `tg_exit_L1_1.scr` row and invoke the
   normal **Approach selected exit** control. Observe positive motion and
   the final presented source endpoint. Reach a one-shot `OSError` at the
   current `exit_rows()` read in `journey_finish_exit`, after that last
   frame, not at initial selection/planning, source-frame refresh,
   `walk_exit_select`, or destination compose. Use the same route to
   reproduce the old callback failure before changing production code.
2. On the repaired path the named refusal is visible. The source level,
   endpoint XY, last presented frame, live exit selection and carried
   progress remain coherent; no handoff or escaped Tcl callback.
   The token is no longer MOVING, its `after_id` is clear, and the fired
   Tcl ID is not pending. Restore the exact reader and retry **Approach
   selected exit** in the held panel, without Stop, reselection, Take,
   movement, Load or Restart.
3. The retry consumes the same current exit and publishes one handoff
   to `l1_1` at the packaged `L1_1_e_L1_2` entry. Compare owner,
   committed overrides, ordered requests, diary and localized rows from
   refusal to arrival before guardian play. Consume the presented 2237
   guardian page and its offered 2238 reply; verify the supported next
   state and preserve the earned reward and diary. Retain a normal
   unfaulted positive-step arrival on the repaired branch; a narrow
   existing consumer control is sufficient.

## Dependent work

1. Reuse the retained earned `l1_2` input, authored row/entry, scheduled
   route and guardian consumer from C279/C295/C303. Bind the real final
   tick and distinguish the reached source frame reads from the later
   arrival revalidation by call site and live route/endpoint. Record
   reached fault and callback/token outcome; no assumed failure from a
   swallowed test exception or a selector read. Prepare the driver
   before opening Tk: check control/idle before root and child creation
   and focus, and recheck activity and target OS foreground after focus
   and immediately before each actual delivery or capture. Stop on
   operator input or wrong target; attended work is background-only.
2. Repair only arrival revalidation/publication. Use the existing
   reached-source refusal contract: retain the final source position and
   frame, retire the finished timer and show the read refusal before any
   destination install. Use the same strict row join and handoff path;
   no retry inside the reader/callback, geometry change, or direct Take
   fallback. Preserve the existing stale-row and destination-preparation
   refusal behavior.
3. Verify the reached refusal and same-control retry through the
   guardian in one held route, plus the focused unfaulted control.
   Keep the measuring surface limited to this failure and its consumer.

## Boundaries and review

PORT_ONLY, generated Tk events if used; no physical/native/captured
admission, native trigger/landing, new route/destination, or whole-game
fidelity claim. Not a C310 proof finalizer or a replay of C295's
destination-compose fault. No protected input changes, generic
transaction layer or broad test suite. Optimization UNMEASURED.

No user prerequisite. Optional UA-C023-ATTACH remains deferred;
UA-OMO-VERSION fulfilled. Review at achieved outcome, a valid early
review condition, or at the N-start checkpoint. Default verifies
specialist execution and independently verifies and activates
`reviews/transitions/RE-C310-to-RE-C311.json`, aligns factual STATE, and
completes the required C310 reporting before substantive 2180. Pass
live STOP/owner/workflow gates and record `begin --iteration 2180`.
