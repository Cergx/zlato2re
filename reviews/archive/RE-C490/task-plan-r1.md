<!-- re-plan {"cycle_id":"RE-C490","revision":1,"status":"active","type":"runtime observation","global_milestone":"G3","baseline_iteration":2630,"review_baseline":2630,"N":1,"latest_review":"reviews/review-RE-C489.md","execution_status":"bounded","authorized_starts":1} -->
# RE-C490 r1/G3 — One same-invocation Kotar calculator observation

Both baselines 2630; N1, sole authorized start and review deadline **2631**.
No carry-over. C489 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start. Recheck live STOP, pause, mode, owner and accounting gates.

## Outcome and acceptance

Acquire one linked calculator invocation from a disposable `slot0` copy.
Retain the pinned static dataflow, the preflight and the runtime record.
Compute and record expected magnitude from the acquired inputs before
consulting event[3], then compare and record match or mismatch. Do not
derive the expectation from the captured final accumulator, event or LIFE
delta. If the preflight fails or this invocation does not provide every
required, linked input, identify the exact missing point/value/join,
retain what was observed and stop. No substituted inputs or second run.
This is observation only, not product acceptance or native/port parity.

## 2631 checkpoints

1. Reuse `reviews/review-RE-C488.md`, the pinned static trace
   `runs/iteration2630-c488/analysis.md` and the retained attempt 8 as
   provenance, not as operands. Resolve paths through `automation.host_paths`;
   pin the disposable `slot0` copy and loaded `Server.dll` and verify the
   planned instruction/module and RNG state bindings. For the analyzed Server
   image the SHA-256 is
   `418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837`.
2. Before any game launch, run the actual observer schedule on a test
   process with corresponding executable points. Retain ordered hits with
   point identity, slot, and effective slot/readback state before and after
   re-arm; prove the complete entry-to-output permutation with at most
   four hardware execution slots, including delivery from the fourth slot
   and delivery after re-use. A generic attach or isolated breakpoint smoke
   is insufficient. Refuse launch if any point or join cannot be qualified.
3. Run once from `runtime/disposable/work`. The operator presses **Space,
   then one LMB on Kotar**; no turn pass. No injected input, automated
   focus changes, INT3 or game code/data writes; use hardware debug
   registers solely for observation. Bind the calculator entry's
   source/target and output buffer to the ensuing calculator frame and
   thread; reject samples from another invocation or a reused buffer.

   | Server point | Required observation from that invocation |
   | --- | --- |
   | `0x140568f3` before draw | Actual low `[ebp-0x8dc]`, high `[ebp-0x8d8]` and RNG state before the call |
   | `0x140568f8` | RNG result in `EAX`; join it to the saved RNG state (retain return-boundary state if it differs) |
   | `0x140569f8` | Multiplier helper return in `EAX` |
   | `0x14056dbf` before add | `EAX`, `[ebp-0x8e4]`, and the reaching `[ebp-0x24]` |
   | `0x14056e07` output store | Buffer address and value about to be written; retain the written event after the store/at calculator return before reuse |

   A pre-instruction breakpoint at the store is not evidence that the new
   event is already in memory. Join the write and readback to the same
   thread, calculator frame and entry-bound event buffer.
4. Bind the observed branch to the static decode. Derive the draw and
   magnitude from the captured inputs using the decoded arithmetic,
   multiplier, rounding and floor; use intermediate returns/operands as
   cross-checks, not the final result as an input. Record the calculation
   before comparing to the written event[3], or name the exact missing
   input/binding and stop. Retain artifacts and verify observer cleanup;
   finish and review at 2631 regardless of outcome.

## Boundaries

No product or implementation work, further target, second game run or
`/loop`. All protected roots and the baseline remain read-only; outputs
stay under `runs/`. Only the operator supplies the manual actions for
this observation. `UA-C023-ATTACH` stays optional and unchanged. RL_24,
P55 and Diary stay parked; G3/G4 remain PARTIAL,
`project_complete:false`. Latest review: `reviews/review-RE-C489.md`.
