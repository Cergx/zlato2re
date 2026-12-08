# RE-C288 r1 review — extend same outcome at 2121

C288 remains OPEN: `extend_budget`, r2 N3, review baseline 2121. One
COMPLETED start 2121 and its report remain accounted; no cycle close or
reporter. No whole milestone or earlier partial cycle is promoted.

1. The exercised Tk consumer delivered an unmarked current-cell click during
   a moving ground route, yielding a zero-step REACHED token and STOPPED /
   retargeted old token with `after_id=None`. Position and l1_2 remained fixed
   through a 1.4 s wait; old-token event count did not grow. The fixed
   empty-step branch retires the old token. This is PORT_ONLY. The test does
   not explicitly retain the old callback identity immediately before the
   click; no pre-fix execution or red/green mutation is recorded. Source
   inspection supports the omitted-retirement defect and risk, not an observed
   pre-fix double step.
2. **Incomplete:** `tests/test_tk_journey_panel.py:6966-6978` waits 1.4 s and
   processes Tk events before starting the new route. A surviving old timer
   could therefore have fired while the zero-step token was REACHED and returned
   harmlessly. The subsequent 0.3 s index-zero observation and three-step
   arrival do not exercise the required overlapping old due interval on the
   new MOVING token. The priest reply is observed, but does not close that
   scheduling gap. Nor does the old token's unchanged event count alone prove
   a callback could not operate on the current token: the shared tick reads
   current motion. Evidence2121's assertion of a demonstrated stale-timer defect
   is narrower: real click and retirement are observed post-fix, while the
   pre-fix consequence is source-derived. Preserve the original evidence and
   report verbatim; this review qualifies them.
3. The same held test retains different-ground redirect, Stop, direct exit /
   destination play and the named moving-exit Save/Load at exercised scopes;
   no general atomicity is established. The new click's reached preparation
   refusal is not required unless necessary to its interruption.

Next: repeat the actual zero-distance interruption and start the new ordinary
route while the captured old callback deadline is still in the future; measure
both old and new due times and live position/token events through the old due
interval and the new route's own due interval, allowing genuine progress.
Continue once to endpoint and offered reply; retain criterion 3. A bounded
consumer-observing red/green control of the omitted retirement, if practical,
should demonstrate that the intended assertion detects the defect, restoring
production behavior immediately. Avoid instrumentation that cancels or delays
the very timer being evaluated; record scheduling if the timing window cannot
be achieved. `event_generate` is a real Tk widget event, not physical mouse
input or native-game behavior.

The 501.891 s single held scenario is not an optimization benchmark;
optimization UNMEASURED. No native route, trigger, landing or timing parity.
No game, debugger, tests or builds were run by this reviewer.
UA-C023-ATTACH remains optional/deferred; UA-OMO-VERSION fulfilled.
