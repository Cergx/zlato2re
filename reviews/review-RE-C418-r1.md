# RE-C418 r1 final review — CLOSED PARTIAL; ordinary consumer still bypasses the transaction

**Decision: `close_partial` → RE-C419 r1/G5/N3.** RE-C418 baseline/review
baseline2465; canonical partial starts/reports2466–2467 count (2/10), final
interval2/2. No failed, interrupted or unfinished start remains. The interval
review is mandatory at N2; `acceptance_met:false`, G5 and
`project_complete:false`. Eight unused C418 ceiling starts do not transfer.
One C418 reporter is required after verified C419 activation.

## Actual behavior and retained proof

- `commit_placed_reply` wraps `session.choose`, and `choose_journey_reply`
  calls it with `journey=True`. The Journey path retains the returned close in
  `journey_panel['last_reply_result']`, increments `reply_calls`, prepares the
  next panel, and on preparation failure restores the session snapshot plus
  count/result before republishing the same offer. This is a real production
  source/caller repair over C417.
- The retained gated Journey test closes P333 page4648 with `last_reply=4649`,
  asserts one `closed_view` relation with `command_id 0x03000002` and
  `set-tribes-relation`, and observes visible `1 set-tribes-relation effect(s)`
  status. A no-reply actor reopen returns page4648 without that status. The
  recorded focused checks are 2 OK52.092s and dual harness 1 OK53.457s; neither
  was rerun by this review.
- `runs/iteration2467-c418/manifest.json` SHA
  `87e4876a2f9ac59e5a81500605fd3fc2fc0f5e9972e8323a3142b4eb7190cd04`
  joins two child argv/return codes/streams and six current source/test hashes.
  It is a fresh runner artifact, not the required joined consumer artifact.
- Behavior remains production-Tk PORT_ONLY with real widgets, programmatic
  events and mocked mainloop. No physical pointer, native/captured parity,
  native admission, new route/schema, persistent tribe-state model or measured
  optimization was added. C414's broader matrix and native parity stay parked.

## First unmet predicate

**The required C395 ordinary placed consumer does not use
`commit_placed_reply` at all.** That test starts `input_play.main` without a
`placed_session`; `choose_placed_reply_by_number` therefore takes its separate
stateless branch, calls `placed_dialogue.choose_placed_reply`, then reopens via
`open_placed_dialogue_at`. The new helper is reached only when a session exists
(or through the Journey callback. `commit_placed_reply` also increments counts
only for `journey=True`, so the ordinary session branch has no call count or
retained-result publication either. The claim that both existing consumers
share one returned-result transaction is unsupported.

The ordinary test still demonstrates 1283→544 and later4649 close/reopen, but
it does not wrap/count the real handler, retain its return, assert the relation
`command_id`, assert reply-time visible relation status, or compare complete
declared state with an authored allowlist. Its six-population continuity
projection compares two observed sets and omits most `print_inspect` fields;
saved/checkpoint pre/post bytes are not asserted. The Journey test likewise
compares only five populations and selects the rendered reply by generic
`1. ` text prefix rather than packaged source line/emitted key. Its viewer
return code0 remains hardcoded, although the distinct CLI child return code is
observed.

C418's final manifest contains no widget/key mapping, handler count/return,
parsed page/reply/effect, visible status, complete state pairs, held/fresh
argv/PIDs, saved-byte pre/post comparison or nested child-manifest hashes. The
reused child tests still write `runs/iteration2451-c411/manifest.json` and
`runs/iteration2465-c417/manifest.json`, overwriting earlier-cycle artifacts
instead of writing fresh C418 per-consumer outputs. Current SHA-256 values are
`872b61f988eb152f309aec4f7337fa2ca9b424158396629d9945bce74aaa4c4b` and
`1f2d4c5c45240c8f08cdf1dbf1c32df74be3c3446cddfeef44649e08369fb262`.
This is a provenance regression, not evidence that the historical behavior
failed. Immutable finish bodies and evidence remain unchanged; their broad
"both paths"/"dual acceptance" wording is not accepted as full C418 acceptance.

## Distinct successor: RE-C419 r1/G5/N3

Close C418 at the achieved Journey transaction repair, not as completed
dual-consumer acceptance. C419 is a broader production integration: put the
stateless ordinary viewer, retained placed session/Journey and existing CLI
reply-result consumer on one explicit returned-result contract, then verify
those real consumers rather than another fixture-only pass.

1. **2468 — bind every production reply caller.** Inventory the stateless
   ordinary viewer, session-backed ordinary viewer, rendered/ordinal Journey
   and CLI raw/ordinal paths. Move the existing stateless evaluator/reopen
   sequence behind the same returned-result boundary without inventing a
   second dialogue convention or changing authored effect application. Define
   one call/return/count/status record and the exact continuation/close/
   preparation-refusal semantics for each consumer.
2. **2469 — integrate and observe the ordinary consumer.** Preserve C395's
   packaged1283→544 and4648/reply4649 behavior while consuming the shared
   result. Bind the control to source reply key4649, retain one exact relation
   record, publish status after successful frame preparation, and prove a
   non-closing continuation plus refusal/retry does not replay or lose state.
   Keep the CLI's existing exact result printer as an independent consumer.
3. **2470 — joined acceptance.** Verify ordinary viewer, Journey and CLI with
   complete declared-state/allowlist and saved/checkpoint byte joins,
   no-reply reopen, altered-state Load/wrong-path retry and distinct OS reader.
   Give every consumer a fresh C419 output path; the runner must join or hash
   those artifacts and actual child argv/PIDs/return codes/streams without
   overwriting C411/C417/C418.

Acceptance remains PORT_ONLY. No native/captured parity, physical pointer,
open-page Save, generalized world save, persistent tribe-state model, new save
schema, new route planner, P55/Vega/Konal, quest/Diary installation, commerce,
combat or optimization claim. Early review only under the standard achieved-
outcome, invalidated-route, protected-file, repeated-equivalent-failure or
safety conditions. No user action; optimization UNMEASURED.

## Default handoff and reporting

Independently verify the specialist bridge receipt/result and bind its run ID.
Run `python tools/re_workflow.py verify-transition --receipt
reviews/transitions/RE-C418-to-RE-C419.json`, align factual STATE/NEXT without
rewriting owner edits, then `activate`. Dispatch and acknowledge one C418
reporter from `reviews/archive/RE-C418/reporter-inputs.json` with a fresh
parent-clock `recorded_utc` before begin2468. Preserve starts/reports2466–2467,
immutable finish bodies and both fresh/overwritten current manifests; do not
reconstruct prior manifest bytes or transfer unused ceiling starts.

Keep `Iteration:2467`, mode, STOP, owner, roles and searchable STATE. Record
**RE-C418 final r1 CLOSED PARTIAL at2/10 (PORT_ONLY)**: Journey now retains and
visibly publishes one exact returned relation with preparation rollback, but
the actual C395 ordinary path remains stateless and bypasses the shared helper;
handler/state/byte/provenance acceptance remains incomplete. Sole Current NEXT
after verified transition and acknowledged reporting: **RE-C419 r1/G5/N3 —
next2468, review by2470: unify stateless ordinary, session/Journey and CLI
returned-result consumers, then verify exact effect/status/state/no-replay
with fresh joined artifacts. PORT_ONLY.**
