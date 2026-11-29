# RE-C416 r3 final review — CLOSED PARTIAL; consume the returned Journey relation

**Decision: `close_partial` → RE-C417 r1/G5/N3.** RE-C416 baseline2459;
review baseline2462; canonical partial starts/reports2460–2463 count (4/10),
final interval2463 (1/2). No failed, interrupted or unfinished start remains.
`acceptance_met:false`; G5 and `project_complete:false`. The six unused C416
ceiling starts do not transfer. One C416 reporter is required after verified
C417 activation.

## Actual behavior and retained proof

- Commit `6dac22cdea9c269981953ff3471fc09e0baaaee9` replaces the direct
  `panel.on_placed_reply`/session fallback in the gated test with invocation of
  the first rendered Journey reply button whose text starts `1. `. Production
  `prepare_journey_panel` creates those buttons from the current view's
  selectable keys and packaged reply lines. The invoked button closes P333
  page4648, sets `last_reply=4649`, and leaves committed overrides, current
  owner, script owners, requests and party equal to the restored snapshot.
- Recorded check, not rerun: `ZLATO2RE_TK_UI=1 python -m unittest
  tests.test_c415_tk_schema28_w` — 1 OK20.277s. This remains production-Tk
  PORT_ONLY with real widgets, programmatic invocation and mocked mainloop.
  No physical pointer, foreground/focus, screenshot, native admission,
  movement, timing, audio, RNG or captured/native parity was observed.
- C416 retains the earlier schema28 Save, deliberate x2010→2022 mutation,
  held Load, missing-path refusal/valid retry and distinct OS-process
  page-free reader at `(2010,1318)`. Those predicates are not reopened by the
  successor except as directly affected regressions.

## First unmet predicate and production defect

**Exactly one returned/parsed tribe-relation record is still unproven.** The
test does not wrap or count the real Journey `choose` call and does not retain
its returned close. It asserts page closure and `last_reply`, but no
`command_id 0x03000002` / `effect set-tribes-relation` record. The r3 plan's
wrapper/call-count predicate is therefore unmet even though the rendered
button path replaced the disclosed fallback.

No reopen-without-reply is executed. The post-reply equality assertion covers
five populations, not the complete declared state with an explicit authored
metadata allowlist. Walker/origin, policy/result, Diary, identity/source pins,
delivery/publication/retired header and saved bytes are not joined as required.

The artifact contract also fails. There is no
`runs/iteration2463-c416/manifest.json`; the test still writes
`runs/iteration2462-c416/manifest.json`, overwriting r2. The current file SHA
is `5c934da6a645711f182e1b6aca82828f87b900d006904a1165efb9879358777a`;
r2's archived expected SHA `c5ea55d0…` is no longer available at that path.
Evidence2463 discloses the overwrite, but the required fresh C416 provenance
is absent. C415's older unavailable original remains a separate disclosed
loss; do not reconstruct it or redispatch acknowledged C415 reporting.

R3 also adds a second Journey reply convention instead of retiring r2's:
`Choose reply 1 (PORT_ONLY)` at `replay/input_play.py:8744–8746` calls
`choose_placed_reply_by_number(1)`, while `window.on_placed_reply` remains at
`:8957`. That fallback chooses through `reply_session` but then reads
`placed_session.view` at `:5223–5227`. It is not the accepted button path and
is not safe Journey continuation coverage. C417 must remove the duplicate
control/exposure or make every retained Journey path consistently use the
Journey-owned session and returned result.

## Distinct successor: RE-C417 r1/G5/N3

Close C416 at the achieved rendered-button integration, not as completed
acceptance. C417 adds product behavior rather than another fixture-only pass:
the production Journey consumes and visibly reports the one returned P333
relation, while a no-reply reopen proves it is not replayed.

1. **2464 — one Journey reply convention and returned-result consumer.**
   Retire the generic `Choose reply 1` control and unused
   `window.on_placed_reply` exposure after checking all callers. Route rendered
   buttons and Journey ordinal input through `choose_journey_reply` with the
   emitted key. Retain the real `session.choose` return in a Journey-owned
   transient result and publish the existing effect status for a close. Do not
   invent persistent tribe state or mutate committed values. Any retained
   fallback must use `reply_session` for close/non-close continuation.
2. **2465 — exact relation and no-effect reopen acceptance.** Through the real
   production Tk controls, identify the rendered4649 button by its packaged
   source reply line and emitted-key order, wrap/count the real handler, invoke
   once, and assert the exact returned relation record plus visible completion
   status. Compare complete declared state with a field-level authored
   open/close allowlist and unchanged saved bytes. Reopen P333 through the
   actor control without replying; require no new handler call, retained
   relation result, effect publication or state mutation beyond expected open
   metadata. Write a fresh `runs/iteration2465-c417/manifest.json`; each
   iteration uses its own output directory.
3. **2466 — reached defect only, otherwise early review.** Repair only a
   defect or remaining predicate reached by that real consumer. Do not
   manufacture a third start or revive C414's broader matrix/native arm.

Acceptance remains production-Tk PORT_ONLY with real widgets, programmatic
events and mocked mainloop. No physical pointer, native/captured parity,
open-page Save, generalized world save, persistent tribe-state model, new save
schema, new route planner, P55/Vega/Konal, quest/Diary installation, commerce,
combat or optimization claim. Run only the gated widget consumer and directly
affected checkpoint/terminal/Tk-dialogue checks after the final edit.

## Default handoff and reporting

Independently verify the specialist bridge receipt/result and bind its run ID.
Run `python tools/re_workflow.py verify-transition --receipt
reviews/transitions/RE-C416-to-RE-C417.json`, align factual STATE/NEXT without
rewriting owner files, then `activate`. Dispatch and acknowledge one C416
reporter from `reviews/archive/RE-C416/reporter-inputs.json` with a fresh
parent-clock `recorded_utc` before begin2464. Preserve starts/reports2460–2463,
all immutable finish bodies, r1/r2/r3 archives and the C415 overwrite
disclosure. The six unused C416 ceiling starts do not transfer.

Keep `Iteration:2463`, mode, STOP, owner, roles, searchable STATE and all
immutable finish bodies. Record **RE-C416 final r3 CLOSED PARTIAL at4/10
(PORT_ONLY)**: the rendered Journey reply button closes page4648 with
last_reply4649 and five retained populations, but exact returned relation,
no-effect reopen, complete state/provenance and single-convention cleanup are
unmet. Sole Current NEXT after verified transition and acknowledged reporting:
**RE-C417 r1/G5/N3 — next2464, review by2466: consume one returned P333 tribe
relation in production Journey, retire duplicate reply routing, and prove
complete-state/no-effect reopen in fresh consumer provenance. PORT_ONLY.**
