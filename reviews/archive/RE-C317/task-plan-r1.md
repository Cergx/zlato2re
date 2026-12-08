<!-- re-plan {"cycle_id":"RE-C317","revision":1,"status":"active","type":"Calculated Journey scheduled actor movement chunk recovery","global_milestone":"G2","baseline_iteration":2190,"review_baseline":2190,"N":3,"latest_review":"reviews/review-RE-C316-r5-close.md"} -->

# RE-C317 r1 — Recover an unpresented scheduled actor movement chunk

## Outcome and accounting

When a nonfinal scheduled Priest Go chunk walks successfully but preparing
its next map photo refuses, keep the last presented position, frame and
committed step history. The same selected Go resumes from that position
and opens the offered Priest dialogue without a reload or hidden progress.
`journey_motion_tick` currently appends `step` events before preparation,
rolls back XY/index but keeps those entries, and calls preparation again
in its exception handler. This is a source-inspected candidate defect until
reached by the ordinary Tk consumer. It is not C316 initial ground retarget,
C309 next-timer refusal after a presented chunk, or C294 first-page refusal.

Baseline and review baseline 2190. N3, first start 2191, review by 2193
before 2194, whole-cycle max 10 unique starts. Begin durably before work;
failed, research-only and interrupted starts count. C316 is archived and
must be reported and acknowledged before substantive C317 work.

## Intended consumer acceptance

1. Reuse the held earned `l1_2` schema16 checkpoint and actual selected
   `L0.P741_priest1` Go route from C294. Observe at least one committed
   presented chunk before reaching a nonfinal, multi-step candidate chunk.
   Restore the real photo constructor before the one-shot refusal, scoped
   to that movement tick (not Go planning, initial frame, final arrival or
   page). Record at the reached fault the walker/index and rejected step
   range, the installed photo and the executing Tcl registration. Capture
   the old step-history/position disagreement or extra preparation from
   this specific invocation, rather than a harness exception or a prior
   cycle's fault.
2. In the same panel on the fixed path, require exact last presented
   Player/scene/XY/index, installed photo identity and RGBA, actor choice
   and offered-control state. Committed step events stay unchanged; allow
   one refusal diagnostic, no second preparation, actor open, pending
   motion callback or escaped callback. Status explains the refusal and
   the route is stopped. The starting, reached-fault and post-return
   samples must identify the same token and distinguish attempted steps
   from published ones; saved input and earned progress stay unchanged.
3. Use the same Go button with the same selection before any Stop,
   reselection, Load or Restart. Observe the route's source at the retained
   XY and actual positive-step completion with ordered presented steps and
   one actor open. Invoke the offered reply from actual page 5224 and
   consume 568. Compare owner, committed overrides, ordered requests,
   diary and rows, with bracelet 1019×1. Keep an unfaulted Go control
   and preserve no-rewind behavior for a next-timer registration refusal
   following a successfully presented chunk.

## Dependent work and boundaries

- Confirm the producer and actor route using C294
  (`evidence/product-iteration-2136.json`, `evidence/product-iteration-2137.json`)
  and use existing C309 timing observations to distinguish next-timer
  registration from presentation. Acquire the reached old behavior on
  this one ordinary action, then repair only the chunk publication
  boundary and run the focused fixed/retry scenario. Combine dependent work
  when possible; no budget quota, full suite or C316 replays.
- Keep the existing planner, token-bound scheduler, actors/exits and
  authored effects. Preserve already presented chunks; protect only failures
  before the candidate photo is published, not arbitrary partial Tk widget
  publication or rollback of already committed effects. No new checkpoint
  schema, native execution or native parity claim.
- PORT_ONLY. Read live STOP/control and verify owner and operator idle
  before Tk creation/focus. With the target foreground, verify exact
  Win32 HWND/PID and unchanged last-input tick immediately before each
  generated control delivery/capture; abort on mismatch/new input.
  Generated Tk is not physical input. Remain background-safe while
  attended; a skipped desktop check is not acceptance.
- Review early only on achieved outcome, material route invalidation,
  necessary protected writes, or equivalent failures with no useful
  in-plan alternative. Immediate safety stops apply. No user prerequisite;
  UA-C023-ATTACH optional/deferred and UA-OMO-VERSION fulfilled.

Latest review: `reviews/review-RE-C316-r5-close.md`. Default independently
verifies specialist execution and the transition, aligns STATE, activates
C317, then dispatches the one C316 reporter with fresh `recorded_utc` and
acknowledges it before durable begin 2191. STOP/mode/owner/roles/LOOP unchanged.
