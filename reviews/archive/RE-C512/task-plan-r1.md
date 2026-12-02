<!-- re-plan {"cycle_id":"RE-C512","revision":1,"status":"active","type":"bounded static observation","global_milestone":"G3","baseline_iteration":2641,"review_baseline":2641,"N":1,"latest_review":"reviews/review-RE-C511.md","execution_status":"bounded","authorized_starts":1,"next_iteration":2642,"review_by_iteration":2642,"reporter_required":true} -->
# RE-C512 r1/G3 — Saved C510 factor replay with isolated forecast

Both baselines 2641; N1; sole authorized start and review checkpoint
**2642**. No C511 carry-over. Default verifies the strategist result
and transition, aligns STATE, activates C512 with no C511 reporter,
then passes live STOP/ownership/accounting gates and records the
durable begin before any substantive verification work.

## Outcome and acceptance

One background task on the saved C510 guard invocation: prove that the
forecast can be produced with no access to the answer, then compare it
with the saved same-call return and localize the first X discrepancy.
The run must say **retrospective check**, not fresh blind capture;
it cannot retroactively repair C510's failed read barrier.

1. **Collect inputs without the answer.** From the retained trace
   `runs/iteration2641-c510/phaseb/hits.jsonl`, export only the fields
   needed for calculation and invocation binding through the observed
   `F_ROW3`. Stop before result rows, with no read-ahead into answers.
   Include branch/terms, numeric inputs, captured precision metadata
   and pinned calculation constants as applicable. Stage 1 gets no full
   trace, old forecast, analysis, `F_X`, `F_H`, `F_P`, `FACTOR_RETURN`
   or equivalent answer. Reserve the full trace digest check and
   `evidence/product-iteration-2641.json` for stage 2.
2. **Stage 1: forecast and persist.** Run it separately in a fresh
   inputs-only sandbox directory. Record the pre-run directory listing
   and allowed inputs. Physically absent means no full trace or answer
   artifact in that sandbox, not merely an ignored field. Enforce a
   file-access boundary so there is no read path to the answer via the
   parent directory, absolute paths or inherited handles; a different cwd
   alone is not proof. Verify refusal of an attempted answer read and
   verify stage 2 refuses when a completed forecast is missing. Persist
   and hash the forecast (S, D, X/bits, rounded percentage, invocation
   identity); retain a record of successful close/commit before comparison.
3. **Stage 2: open and compare.** Verify the committed forecast and its
   digest before opening the retained answer for the first time in the
   split run. Join uniquely to the pinned C510 invocation by session,
   target and thread/calculator-frame/output-buffer identity. Compare
   against its actual `FACTOR_RETURN`, `F_P` and `F_X` bits without
   overwriting or retuning the forecast. Record the read order, manifest
   and numerical checks, not just percent equality.
4. **Localize X.** The C510 baseline is `1101535379` vs captured
   `F_X=1101535380` (1 ULP); `F_H` corroborates the captured X bits.
   Use retained instruction/constant evidence and control-word samples
   to test plausible multiply/add orders, constant encodings, per-op
   rounding versus retained x87 precision, and store/reload boundaries
   on the observed empty-row path. Record candidate intermediate/result
   bits and the earliest supported divergence, not just a final match.
   If more than one path fits or an intermediate was not recorded, name
   the first undecidable operation or precision, its location if known,
   and the exact operand/result/precision observation that would resolve
   it. A matching candidate alone is not proof of the executed path.

## Evidence, limits and close

Keep the verification means and artifacts project-local and the saved
C510 inputs unchanged. Record the results, digests, controls and any
unresolved X branch in `evidence/product-iteration-2642.json`. No game
launch, input, debugger, new capture, INT3, game/runtime writes, product
changes or `/loop`. No new playable/admitted behavior, native/port parity
or measured optimization; G3/G4 remain PARTIAL. RL_24, P55 and Diary
stay parked; no user action required. `UA-C023-ATTACH` stays optional.

Finish and review at 2642 even if the barrier or comparison fails; retain
the actual verdict and consumed start, no retry or extension. Activate
RE-C513 r1/G3 as a paused administrative handoff: both baselines 2642,
schema-only N1, zero authorized/counted starts, no carry-over and no
reporter of its own. Dispatch exactly one C512 reporter from the later
C512 close archives (`reviews/archive/RE-C512/reporter-inputs.json`),
with fresh parent-clock `recorded_utc`; verify and acknowledge it, then
remain paused. No further work or `/loop`.
