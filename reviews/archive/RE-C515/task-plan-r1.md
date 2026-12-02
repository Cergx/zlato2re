<!-- re-plan {"cycle_id":"RE-C515","revision":1,"status":"active","type":"paused administrative handoff","global_milestone":"G3","baseline_iteration":2643,"review_baseline":2643,"N":1,"latest_review":"reviews/review-RE-C514.md","execution_status":"paused","authorized_starts":0,"reporter_required":false} -->
# RE-C515 r1/G3 — Paused administrative handoff

Both baselines 2643; schema-only N1; **zero authorized or counted starts**.
No carry-over, substantive target, next iteration or review deadline.
The schema's `active` value and the helper's computed `execute` or next
ID do not authorize a start. C515 has no reporter.

## Outcome and acceptance

Complete the single required C514 results handoff, then remain paused.
Default independently verifies and binds the C514 specialist result,
verifies `reviews/transitions/RE-C514-to-RE-C515.json`, aligns STATE at
2643, and activates this handoff. Dispatch exactly one C514 reporter
using `reviews/archive/RE-C514/reporter-inputs.json` and a freshly sampled
parent-clock `recorded_utc`. Accept only the verified `@task` execution
and the unique complete C514 result; acknowledge it before recording
the settled pause. A failed gate stays pending, not a basis to begin RE
or duplicate a completed dispatch. C513 has no report; do not repeat C512.

## Boundaries and retained context

C514 closed `completed` at 1/1 on its planned retained-data fallback.
C502/C510 captured only empty resource rows. The static handle→row→
`[row+0x7c]` path is known; equipment→valid handle is not bound to a
concrete native invocation. Raw saved C510 factor 21/draw 7 and C496
factor 22/draw 6 match `FACTOR_ROUND` bit-for-bit and round to stored 6
and 5, respectively, with zero addends. No new gameplay, admission,
PORT_ONLY behavior, native/port parity or measured optimization.
G3/G4 remain PARTIAL; RL_24, P55 and Diary stay parked.

The no-game window ends after C514 reporting: the next necessary
observation requires a game launch. One operator action for future work:
authorize one disposable session for an enemy attacking the equipped
hero (or an existing save with an armed adjacent NPC as an alternate
setup). Source/target parameterization and preflight of the C506
observer belong under that authorization, not in C515. The present
observer pins source 22 and excludes target 22. Confirm the equipped
target, valid handle, `F_ROW3 != 0` and `[row+0x7c]` term read in the
same admitted ordinary-attack call. See `reviews/review-RE-C514.md`.

No new start, game, debugger, input, INT3, game/save or product writes,
retry, or `/loop`. Keep mode, STOP, owner and roles unchanged.
`UA-C023-ATTACH` stays optional; `project_complete:false`.
