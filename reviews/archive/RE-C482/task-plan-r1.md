<!-- re-plan {"cycle_id":"RE-C482","revision":1,"status":"active","type":"bounded read-only combat analysis","global_milestone":"G3","baseline_iteration":2626,"review_baseline":2626,"N":2,"latest_review":"reviews/review-RE-C481.md","execution_status":"bounded_static_only","authorized_starts":2} -->
# RE-C482 r1/G3 — One ordinary attack: calculation and state changes

## Outcome and acceptance

Recover the original binary contract for one ordinary attack candidate,
from player action through authoritative resolution to state changes.
Prioritize the normal direct-delivery branch. Establish reachability
where the evidence supports it; do not identify a conditional branch as
the one taken by an actual player attack without a joined observation.
No gameplay implementation or port/native acceptance is in scope.

Deliver one ordered trace with a retained artifact for each link: module
version/build identity and full SHA-256, caller/callee and callsite/branch
VA, gates, inputs (field reads), and outputs (event fields/state writes).
If a version label is unavailable, state that and use the exact hash as
the build pin. Separate confirmed static flow, synthetic executed-byte
controls, retained runtime baselines, inferred semantics and unresolved
calls. State which branch predicates and instance values remain unknown.

Record arithmetic order and signedness, equipment/status inputs, random
source, draw order/count and inclusive/exclusive bounds, rounding and
clamps where supported; say which are absent from the inspected path or
unresolved. Distinguish the calculator's proposed magnitude from actual
LIFE/ENERGY stores and list their order and refusal conditions. Give one
worked case only if the selected chain binds: explicit inputs, branch
conditions and random values, intermediate results and final state. A
calculated example is not an observed native outcome. Otherwise report
the first unbound link, what later portions are only conditional, and
the narrowest check that distinguishes the remaining interpretations.
If that check needs a later live comparison, specify the exact setup,
action and observable comparison, including any prerequisite that
prevents specifying or running it now. Do not execute it in this cycle.

## Dependent work — two starts maximum

1. **Produce the five-dword event contract.** Reuse the pinned Client
   `0x120c80a4`/`0x120c7358` → host `0x40fEE4`/`0x415e88`/`0x4167fb`
   → Server `0x140294A0` selector2 → `0x14017AA4` and queue/cue evidence.
   Record the boundary where ordinary target admission or the selected
   action is not proven. At `0x1401bbcc`, join source key, stored target
   key and mode to the actual receiver of `0x14055c58`. Follow the
   retained normal output branch and the `0x14053e08`/`0x140557d0`
   selector/mask helpers into only the dependencies that determine its
   gates, RNG/rounding and event values. Preserve the alternatives at
   the first unresolved predicate rather than forcing a row or target.
2. **Consume that same event and close the trace.** Join the exact direct
   buffer and mode to `0x1401ccac`, event flags/magnitude, LIFE
   `+0x14fc` and `0x14019674`'s `+0xf58` guard. Follow post-event order
   through `0x14054ee4`/`0x1400c280`/`0x1400c1fc` and any supported
   LIFE/ENERGY writes. Confirm material ordering, gates and rounding
   against pinned section-mapped x86 rather than decompiler types alone.
   Combine with step 1 for the acceptance trace and worked case or the
   first-unbound-link report. No alternate-mode census or death/loot
   sweep; mode `0x20` deferred delivery is a boundary, not a substitute.

## Reuse and boundaries

- Read `evidence/product-iteration-{808,811,812,813,820,895}.json` and
  their retained listings first. `812`/`895` reference the full calculator
  decompile. `910` is superseded on transport by `941`, whose executed
  synthetic control ends before ordinary action/callback behavior.
- `evidence/product-iteration-1373.json` through `1382` bound the prior
  admission limits. Use 1378's corrected calculator receiver and existing
  mapped code for `0x140557d0`; its Ghidra `NO FUNCTION` did not disprove
  a body. Do not repeat coordinate probes or re-prove transport. Use an
  additional static read only where it distinguishes an actual ambiguity
  along the chosen path.
- Pins (full identities also in evidence 941):
  Server.dll `418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837`;
  Client.dll `fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16`;
  GoldenLand.exe `7854019e6c0a6c2bfde6425c5799afca654d174a31cdaa7a624c3e17842109ff`.
  Resolve authoritative inputs through `automation.host_paths`; only
  read them. Retain derived evidence in project-local outputs.
- No product or admission edits, live runtime/game/input/debugger,
  target hunting or in-combat save. No RL_24, P55 or Diary work.
  No measured optimization target. No user prerequisite;
  `UA-C023-ATTACH` stays optional.

## Entry and review gates

Latest review: `reviews/review-RE-C481.md`. Default verifies the transition,
aligns STATE and activates, then verifies and acknowledges C481 reporting
before any C482 start. Both baselines are 2626; 2627 is the first eligible
durable begin only after live STOP, pause, ownership and workflow checks.
Do not treat the helper's displayed next iteration, older desktop envelope,
or schema ceiling of 10 as additional authorization. Do not resume `/loop`.

Review immediately when the second start finishes (normally 2628), or early
on achieved outcome, material invalidation, required protected-file change
or repeated equivalent failure with no useful in-scope pivot. Count failed
and interrupted starts. Close honestly at review: no extension, extra start
or renamed continuation. Complete normal closure/reporting and leave
execution paused; no substantive successor is authorized.
