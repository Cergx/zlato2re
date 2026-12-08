<!-- re-plan {"cycle_id":"RE-C418","revision":1,"status":"active","type":"Shared returned-result transaction for ordinary placed and Journey replies","global_milestone":"G5","baseline_iteration":2465,"review_baseline":2465,"N":2,"latest_review":"reviews/review-RE-C417-r1.md"} -->
# RE-C418 r1 — One returned-result transaction for both dialogue consumers

## Outcome and accounting
RE-C417 final r1 is CLOSED PARTIAL at2/10 (PORT_ONLY). Canonical partial
starts/reports2464–2465, final plan r1, closure and reporter inputs are under
`reviews/archive/RE-C417/`; review:`reviews/review-RE-C417-r1.md`. The one
unused C417 ceiling start does not transfer. Default verifies
`reviews/transitions/RE-C417-to-RE-C418.json`, aligns STATE/NEXT, activates
C418, then dispatches and acknowledges one C417 reporter before begin2466.

C417 retires the duplicate Journey reply control/callback and the rendered
button closes/reopens P333 with one observed `closed_view` relation. The actual
`choose_journey_reply` path still discards the returned close; the new
`reply_calls`, `last_reply_result` and relation-status branch exist only in
`choose_placed_reply_by_number`, which the rendered button does not call.

C418 repairs that shared source/caller defect across both existing production
consumers, rather than extending the narrow P333 artifact tail. Baseline/review
baseline2465; **N2: starts2466–2467 maximum**, hard maximum10 unique starts.
Review early if the complete outcome is achieved. No new gameplay route, save
schema or native arm is introduced.

## One integrated outcome
**2466 — shared returned-result transaction.** Inspect every caller, then make
the ordinary placed-dialogue path and production Journey use one production
transaction for the real session reply: invoke the bound handler once, retain
its return, count the call, and publish exact returned effects only after the
next visible frame prepares successfully. Preserve each consumer's existing
authored effect application; do not route through a test-only callback or add a
second reply convention. A non-closing continuation keeps the same session,
clears close-only result state and publishes the next page. A preparation
refusal restores the prior result, count, status and offer. Remove the parallel
Journey result/status branch once the shared transaction owns it.

**2467 — dual-consumer acceptance.** Reuse two already supported real widget
routes. In C395's ordinary placed consumer, drive the packaged P333
1283→544 non-closing continuation and the later4648/reply4649 close. In
C415/C417's restored schema28 Journey consumer, open page4648 through the actor
control and invoke the rendered source reply button once, then reopen without
replying. Bind controls by packaged source reply line and emitted key, not a
generic ordinal caption.

For each consumer, assert one real handler call per reply, retained exact
return, `last_reply=4649`, exactly one parsed relation record
(`command_id 0x03000002`, `effect set-tribes-relation`) and visible relation
status after the close. Compare complete declared state before/after/reopen
with an explicit field-level allowlist for authored open/close/continuation
metadata; unrelated populations and saved/checkpoint bytes remain identical.
Reopen adds no handler call, relation result, effect publication or state
replay. Retain altered-state Load, wrong-path retry and the distinct page-free
OS reader.

Write fresh `runs/iteration2466-c418/` and `runs/iteration2467-c418/` outputs.
The final manifest joins both consumers' widget/key mapping, handler
count/return, parsed page/reply/effect, visible status, complete state pairs,
held/fresh argv/PIDs, actual child return codes/streams and
source/saved/product/test/resource hashes. Never report a hardcoded in-process
viewer return code as an observed process exit. After the final edit run only
these two consumers and directly affected checkpoint/terminal/Tk-dialogue
checks.

## Observable acceptance
- Ordinary placed and Journey replies share one returned-result transaction;
  each bound real session handler is invoked exactly once and its return is
  retained.
- The ordinary consumer visibly continues 1283→544 and then closes through
  4649; the Journey rendered button closes page4648 with `last_reply=4649`.
- Each close retains and visibly reports exactly one parsed
  `0x03000002`/`set-tribes-relation` record; no duplicate effect is published.
- Complete declared state changes only by the explicit authored metadata
  allowlist; unrelated populations and saved/checkpoint bytes remain intact.
- No-reply reopen in each consumer adds no handler call, relation result,
  effect publication or state replay.
- Preparation refusal restores the prior result/count/status/offer, and a
  non-closing continuation clears close-only result state.
- A fresh C418 artifact joins both real consumers, exact handler/effect/status
  and complete state/process/source/resource provenance without overwriting
  C417.
- Existing altered-state Load, wrong-path refusal/retry, distinct OS reader and
  unrelated Journey contexts/schemas retain their behavior.

## Necessary reuse and boundaries
Reuse C395's ordinary placed widget route, C415/C417's production launcher and
schema28 staged decoder, `walk_save_l33_p333_position`,
`walk_load_l33_p333_position`, existing rendered reply controls,
`effect_status_notes`/`placed_reply_status` and the background-safe widget
seam. C414's broader matrix and native parity stay parked.

Acceptance remains production-Tk PORT_ONLY with real widgets, programmatic
events and mocked mainloop. No physical pointer, native/captured parity,
open-page Save, generalized world save, persistent tribe-state model, new save
schema, new route planner, P55/Vega/Konal, quest/Diary installation, commerce,
combat or optimization claim. Early review on achieved outcome, materially
invalidated route/scope, necessary protected-file change, repeated equivalent
failure without a useful in-plan alternative, or immediate safety stop. No
user action; optimization UNMEASURED. G5 remains PARTIAL;
`project_complete:false`. Latest review:`reviews/review-RE-C417-r1.md`.
