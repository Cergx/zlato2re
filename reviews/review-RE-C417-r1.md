# RE-C417 r1 final review — CLOSED PARTIAL; unify the actual reply-result consumers

**Decision: `close_partial` → RE-C418 r1/G5/N2.** RE-C417 baseline/review
baseline2463; canonical partial starts/reports2464–2465 count (2/10), final
interval2/3. No failed, interrupted or unfinished start remains. The early
review is justified by a materially invalidated implementation route: the new
returned-result/status consumer was wired into a different reply function from
the rendered Journey button. `acceptance_met:false`; G5 and
`project_complete:false`. The one unused C417 ceiling start does not transfer.
One C417 reporter is required after verified C418 activation.

## Actual behavior and retained proof

- Commits `649fe3d2c6` and `3d34dd7244` retire the generic Journey reply control
  and `window.on_placed_reply` exposure. Rendered reply buttons and Journey
  ordinal input call `choose_journey_reply` with the emitted key.
- The recorded gated production-Tk check, not rerun here, is
  `ZLATO2RE_TK_UI=1 python -m unittest tests.test_c415_tk_schema28_w` —
  1 OK22.885s. The real rendered button closes P333 page4648, sets
  `last_reply=4649`, and a no-reply actor reopen returns page4648. This remains
  production-Tk PORT_ONLY with real widgets, programmatic invocation and mocked
  mainloop; no physical pointer, native/captured parity or native admission was
  observed.
- Fresh `runs/iteration2465-c417/manifest.json` has SHA
  `2c402a4f9e383d48ed541d145fa18d147f4a102d2826314575e4d7cdf92505fa`.
  It records ten events, viewer PID20192, distinct OS child PID14208, actual
  child return code0/streams, held/fresh argv, source/saved SHA
  `a542002569916e6dfc3c6240bc88bddc9387e62777b8ff7f22a6f5c899efb220`, and
  four source hashes that match the current files. The relation event contains
  `command_id 50331650` (`0x03000002`) and `set-tribes-relation`.
- Independent inspection of the retained complete `print_inspect` snapshots
  finds only authored open/close metadata changes between opened→continued and
  continued→reopened. The test itself compares only five populations. C417
  retains C416's schema28 Save, x2010→2022 mutation, missing-path refusal/valid
  retry, held restore and distinct page-free OS reader.

## First unmet predicate and production defect

**The actual rendered Journey button does not retain or visibly publish the
returned close result.** `choose_journey_reply` calls `session.choose(key)` and
discards its return. The new `journey_panel['reply_calls']`,
`journey_panel['last_reply_result']` and `Journey reply consumed` status are in
`choose_placed_reply_by_number`, which the rendered button does not call.
The test instead reads `created[0].closed_view` afterward. Its continued status
is only the walker line, and it asserts only the relation's `effect` name, not
`command_id`, one wrapped handler call, a retained return or visible relation
publication. Evidence2464/2465's “consumed one returned relation” wording is
therefore withdrawn as a Journey returned-result claim; the underlying
`closed_view` relation remains observed.

The required complete declared-state verifier is also absent: equality is
checked for `committed_overrides`, `current_owner`, `script_owners`,
`quest_requests` and `party` only. The manifest permits an independent metadata
diff, but no explicit field-level allowlist or pre/post saved-byte equality is
asserted. The button is selected by the generic `1. ` text prefix rather than
a packaged-source-line/emitted-key binding, and viewer return code0 is a
hardcoded manifest value rather than an observed process exit. These are
provenance limits, not additional gameplay failures.

## Distinct successor: RE-C418 r1/G5/N2

Close C417 at the achieved single-convention/rendered-button integration, not
as completed acceptance. C418 is a broader source/caller repair, not a renamed
P333 artifact tail: unify the ordinary placed-dialogue and production-Journey
reply paths through one returned-result transaction, then verify both existing
consumers.

1. **2466 — shared reply-result transaction.** Route both actual consumers
   through one production helper that invokes the real session handler once,
   retains its return, counts the call, and publishes exact returned effects
   only after successful frame preparation. A non-closing continuation keeps
   the same session and clears close-only result state. Preparation refusal
   restores the prior result/status/offer. Remove the parallel result/status
   branch rather than adding another callback convention.
2. **2467 — dual-consumer acceptance.** Reuse C395's ordinary placed P333 route
   for the supported 1283→544 non-closing continuation and close, and
   C415/C417's restored schema28 Journey route for rendered4649 close/reopen.
   In each real widget consumer, bind the source reply key, count one real
   handler call, retain the exact close/effect, assert visible status, compare
   complete declared state with an explicit metadata allowlist, and prove
   reopen adds no call/effect/state replay. Keep saved/checkpoint bytes and the
   distinct OS reader green. Use fresh per-iteration outputs.

Acceptance remains production-Tk PORT_ONLY with real widgets, programmatic
events and mocked mainloop. No physical pointer, native/captured parity,
open-page Save, generalized world save, persistent tribe-state model, new save
schema, new route planner, P55/Vega/Konal, quest/Diary installation, commerce,
combat or optimization claim. Run only the two consumers and directly affected
checkpoint/terminal/Tk-dialogue checks after the final edit.

## Default handoff and reporting

Independently verify the specialist bridge receipt/result and bind its run ID.
Run `python tools/re_workflow.py verify-transition --receipt
reviews/transitions/RE-C417-to-RE-C418.json`, align factual STATE/NEXT without
rewriting owner files, then `activate`. Dispatch and acknowledge one C417
reporter from `reviews/archive/RE-C417/reporter-inputs.json` with a fresh
parent-clock `recorded_utc` before begin2466. Preserve starts/reports2464–2465,
immutable finish bodies and the fresh C417 manifest. Do not transfer the one
unused C417 ceiling start.

Keep `Iteration:2465`, mode, STOP, owner, roles, searchable STATE and all
immutable finish bodies. Record **RE-C417 final r1 CLOSED PARTIAL at2/10
(PORT_ONLY)**: duplicate Journey reply controls were retired and the rendered
button closes/reopens P333 with one observed `closed_view` relation, but the
actual button discards the returned result and does not publish relation
status; handler count, exact-record assertion, complete-state verifier and
saved-byte pre/post equality remain unmet. Sole Current NEXT after verified
transition and acknowledged reporting: **RE-C418 r1/G5/N2 — next2466, review
by2467: unify ordinary placed and Journey returned-result reply transactions,
then verify both real consumers with exact effect/status/state/no-replay.
PORT_ONLY.**
