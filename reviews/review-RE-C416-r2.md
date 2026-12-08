# RE-C416 r2 review — acceptance PARTIAL; revise to the existing Journey reply button

**Decision: `revise_approach`.** RE-C416 remains open, PORT_ONLY. Baseline2459; r2 N=1 is spent by canonical partial start/report2462. Starts/reports2460–2462 all count (3/10); no failed, interrupted or unfinished start remains. R3 takes review baseline2462, N=2, next2463 and review by2464. No cycle close, REPORTS reset, activation or reporter.

## Actual behavior and retained proof

- Commit `ba1419a27721eca4ab1e59295baf916864f83cd5` retains the earned schema28 Save, deliberate x2010→2022 mutation, wrong-path refusal/valid retry and restored `(2010,1318)` state. The fresh `runs/iteration2462-c416/manifest.json` records parent PID17332, distinct child PID21288/return0 and page-free child output.
- P333 page4648 opens with emitted replies `[4649,4650]`. The test calls `panel.on_placed_reply(1)` (`tests/test_c415_tk_schema28_w.py:179`), then conditionally calls `created[0].choose(4649)` directly (`:180–181`). The fallback closes the page and sets `last_reply=4649`; five populations are compared equal (`:186–188`).
- The real Journey reply buttons already exist in `prepare_journey_panel` (`replay/input_play.py:5896–5907`). Their Tk `command` is `choose_journey_reply(key)`, which calls the Journey-owned `session.choose` and republishes the panel (`:6014–6043`). R2 did not invoke either button.
- Recorded check, not rerun: gated widget test 1 OK18.952s. This review ran no test, build, game, debugger, input or capture. No physical pointer, native/captured parity or measured optimization was observed.

## First unmet predicate

**No production Journey reply widget event selected emitted4649.** `window.on_placed_reply` is only an attribute assigned at `replay/input_play.py:8954`; the test calls that attribute directly. It is not the command of the rendered reply button. The conditional direct `session.choose` then masks the failed callback attempt. This proves the session fallback, not the required graphical consumer path.

The attempted callback also exposes a concrete wrong-session branch: after `reply_session.choose`, `choose_placed_reply_by_number` checks and republishes `placed_session.view` (`:5216–5227`) instead of the Journey-owned `reply_session`. That branch is not accepted as widget proof and must not be used to hide a non-closing continuation.

Exactly one returned/parsed tribe-relation record remains unretained; no wrapper or call count exists. Reopen-without-reply is absent. The equality assertion still covers only committed/current-owner/script-owner/requests/party, not the complete declared state. The manifest has no actual widget action, callback return/count, parsed effect, child stderr, structured child argv/stream hashes or complete product/test/resource hashes; its claim still says only Save/Load/fresh reader.

## Artifact and accounting correction

R2 correctly stopped writing to C415's directory. `runs/iteration2462-c416/manifest.json` has SHA-256 `c5ea55d0a5619eb88102d6846bf6dec4596b80867f510a62ca4151c08b621813`; it does not restore C415's unavailable original. Keep the r1 overwrite disclosure and immutable evidence/finish bodies. Archive r2 plan/reports verbatim before replacing their metadata; preserve all three starts and outcomes.

## R3 coherent outcome

Keep the same production-Tk schema28 consumer acceptance; do not close or rename the cycle. In start2463, locate the rendered Journey reply button bound to emitted key4649 and invoke that actual Tk button. Wrap the real Journey session `choose` to retain exactly one call and its returned close; assert exactly one parsed `tribe_relations` entry (`command_id 0x03000002`, `effect set-tribes-relation`), page closure and `last_reply=4649`. No direct `session.choose` or test-only callback fallback may substitute for a failed button event.

Compare the complete declared snapshot with an explicit field-level allowlist for authored open/close metadata. Reopen P333 through the real actor control without replying; require unchanged handler count, no relation effect and no mutation outside expected open metadata. Retire r2's unused callback exposure rather than add another event convention; any retained reachable Journey fallback must use `reply_session` consistently and have focused close/continuation coverage.

Write a new `runs/iteration2463-c416/manifest.json` joining actual button action, wrapper call/return, parsed page/reply/effect, complete before/after/reopen states, held/fresh argv/PIDs/return codes/stdout/stderr and source/saved/product/test/resource hashes. Start2464 is reserved only for a defect or remaining acceptance predicate reached by that real path; review early on achieved outcome. Run only the gated widget consumer and directly affected checkpoint/terminal/Tk-dialogue checks after the final edit.

## Default handoff

Independently verify the specialist receipt/result, bind its run ID, then run `python tools/re_workflow.py verify-revision --receipt reviews/transitions/RE-C416-r2-to-r3.json` and `revise`. Do not run `verify-transition`/`activate`; do not dispatch a reporter. Preserve starts/reports2460–2462, all immutable finish bodies, r1/r2 archives and the C415 overwrite disclosure.

Sole Current NEXT after revision: **RE-C416 r3/G5/N2 (3/10; next2463, review by2464): invoke the actual Journey reply button for emitted4649, retain one returned relation effect, prove complete-state/no-effect reopen and publish fresh consumer provenance. PORT_ONLY.**
