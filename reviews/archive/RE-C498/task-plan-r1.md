<!-- re-plan {"cycle_id":"RE-C498","revision":1,"status":"active","type":"bounded static observation","global_milestone":"G3","baseline_iteration":2634,"review_baseline":2634,"N":1,"latest_review":"reviews/review-RE-C497.md","execution_status":"bounded","authorized_starts":1,"reporter_required":true} -->
# RE-C498 r1/G3 — One bounded static observation over saved C496 data

Both baselines 2634; N1, sole authorized start and review deadline **2635**.
No carry-over. C497 was superseded before iteration with zero starts and
no reporter. The ready receipt is not activation: default verifies the
specialist result, binds the pending review, aligns STATE and activates
before a start, and registers durable begin 2635 before substantive work.
Recheck live STOP, pause, mode, owner and accounting gates.

## Outcome and acceptance

One static pass over the saved `runs/iteration2634-c496/phaseb1/` files
only (`hits.jsonl`, `output.jsonl`, `comparison.json`, `expectation.json`
and the retained run manifest). No game, debugger attach, synthetic
input, product change or `/loop`:

1. Reproduce the C496 forecast from `hits.jsonl` alone: derive the
   forecast value and persist it before any read of the output event,
   then compare with `output.jsonl`/`comparison.json` and report
   match/mismatch with the exact arithmetic chain.
2. Classify every input consumed by the derivation as state-derived
   (e.g. seed read from the traced state) or trace-intermediate (values
   sampled at points), and state explicitly which inputs are neither.
3. Priority: establish the origin of the 22% factor on this branch from
   the pinned Server.dll, or name the first missing input precisely
   (address/register/field) and the bounded observation that would
   resolve it.
4. Propose one contrast case with two distinguishable predictions; if
   the saved data is insufficient, name exactly what must be observed
   and why the two predictions differ.

## 2635 checkpoints

1. Inventory the saved phase-B files and their digests against
   `evidence/product-iteration-2634.json`; refuse to proceed on any
   digest mismatch. Derive the forecast from `hits.jsonl` alone and
   persist it before opening `output.jsonl`/`comparison.json`.
2. Join the persisted forecast with the output event and comparison;
   classify every input per acceptance item 2. Trace the 22% factor to
   its Server.dll producer, or record the first missing input with the
   exact address/register/field and the resolving observation.
3. Record the contrast case with two distinguishable predictions (or the
   exact missing observation), then finish and review at 2635 regardless
   of outcome. Close and report, then remain paused. One verified C498
   reporter is required after the C498 close; C497 has no reporter.

## Boundaries

Exactly one static start over saved data. Explicitly forbidden: game
launch, debugger attach, synthetic input, product changes, `/loop`. No
new capture, fixture edits beyond the persisted forecast derivation, or
second start. All protected roots and the baseline remain read-only;
outputs stay under `runs/`. `UA-C023-ATTACH` stays optional and
unchanged. RL_24, P55 and Diary stay parked; G3/G4 remain PARTIAL,
`project_complete:false`. No new gameplay, native admission/parity or
measured optimization. Latest review: `reviews/review-RE-C497.md`.
