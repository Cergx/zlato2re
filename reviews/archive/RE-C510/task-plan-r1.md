<!-- re-plan {"cycle_id":"RE-C510","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2640,"review_baseline":2640,"N":1,"latest_review":"reviews/review-RE-C509.md","execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->
# RE-C510 r1/G3 — One attended retry at the same first guard

Both baselines 2640; N1, sole authorized start and review deadline **2641**.
No carry-over. C509 was a zero-start administrative handoff, superseded
without a reporter. Default verifies the strategist result and ready
transition, aligns STATE, activates and checks live STOP, pause, mode,
ownership and accounting. Register durable begin 2641 before substantive
prep (including preflight and launch prep). No `/loop`.

## Outcome and acceptance

One operator-authorized attended attempt under
`runs/c509-c510/assignment.md`. Reuse the same disposable `slot0.sav` and
the qualified C508 Phase A / C506 Phase B observer setup. Verify the full
SHA-256 pins in the `qualified_c508_setup_sha256` map in
`reviews/transitions/RE-C509-to-RE-C510.pre-transition.json`; pin the
C510 wrapper and the save and Server identities against C508. Use a
fresh C510 run directory; do not mutate old artifacts or execute the old
cycle-specific driver in place.

1. **Both gates before launch.** Fresh synthetic preflight of the pinned
   observer: non-2 target 7; `full7` takes the term chain and `empty7`
   demonstrably skips it, both with `FACTOR_RETURN` 22; explicit 7
   accepted, explicit 5 refused via `SKIP_CALL`, ctx-mismatch rejected
   at binding, flat and early controls, at most four hardware slots.
   Keep the branch-aware schedule and independent return slot. Retain
   an explicit scene/target separation proof for the actual C510 setup:
   source-scene readiness (22,2) stays enabled; attack key binds from
   `CALL_CALC`/`FACTOR_CALL` and must match `[ctx+0x14]`, not a literal.
   Old PASS files are provenance, not fresh results. Any gate failure:
   no launch.
2. **One attended launch only.** Launch from `runtime/disposable/work`.
   After `LOAD_ALLOWED`, the operator loads Quick Save manually,
   approaches the same first guard near legacy tile (267,86) out of
   combat and confirms the intended target. Re-check the loaded scene,
   readiness and the read-only list of alive targets after the approach.
   With the observer armed and same-session confirmation, give a separate
   `ATTACK_ALLOWED`. Only then the operator presses Space and one LMB on
   the confirmed guard; no turn pass, injected input or second strike.
   An unconfirmed gate means no strike.
3. **One call, blind forecast.** Record the actual target key at
   `CALL_CALC` and at `FACTOR_CALL` if reached. Join the trace to the
   accepted session and strike; bind both the key and the comparison to
   one invocation. If it reaches the factor path, persist the percentage
   forecast from that invocation's captured inputs **before reading**
   `FACTOR_RETURN`, then compare with that call's value without tuning.
   Prove the input/return read barrier on the synthetic path before launch;
   the old whole-trace reader is not that proof. Use the observed row
   branch; missing full-path rows are not evidence of an empty branch.
   Record a mismatch or incomplete capture as such.
4. **Classify honestly.** A completed comparison on the confirmed
   guard is the contrast observation; the percentage need not differ.
   Candidate membership alone is not target confirmation; Kotar,
   a miss, or an unconfirmed target is **not** a contrast. For an
   early exit, retain the supporting game line/operator observation,
   trace, or both, and state which confirms a miss. If the observations
   are inconclusive, label the result unconfirmed, not a miss or a hit.
   Legacy tile (267,86) is an approach marker only: no presumed key 1,
   reused key 3, or presumed coefficient.

## Close at 2641 regardless of outcome

Hardware execution breakpoints only; no INT3, game code/data writes or
product changes. Preserve read-only roots and runtime baseline. Keep raw
artifacts under `runs/`; verify teardown (no owned processes or armed
observer left), matched save/source hashes before and after, and unchanged
slot0. Finish the one start with `evidence/product-iteration-2641.json`,
including gate/refusal evidence if it did not launch. No second launch,
strike or further retry without new operator authorization.

Review and close C510 at 2641. The next plan must be a paused
administrative handoff with both baselines 2641, zero starts, no reporter
of its own and no carry-over. After that activation, dispatch and
acknowledge exactly one verified **C510** reporter from the C510 archive
using a freshly sampled parent-clock `recorded_utc`, then remain paused.
No C509 reporter. No new gameplay, product admission, parity or measured
optimization is claimed. G3/G4 stay PARTIAL; RL_24, P55 and Diary stay
parked; `UA-C023-ATTACH` stays optional; `project_complete:false`.
