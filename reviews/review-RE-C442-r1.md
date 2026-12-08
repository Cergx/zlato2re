# RE-C442 final r1 review — CLOSED COMPLETED (narrow packaged fresh-Hero P382 admission)

**Decision: `close_completed` → RE-C443 r1/G3/N3.** Baseline/review baseline2548; final interval2549–2551,3/3; cycle3/10. Canonical starts/reports2549–2551 are all `completed`; no failed, interrupted or unfinished ID exists. Seven unused ceiling starts do not transfer. Early review is warranted because the declared admission dependency is achieved, not because N is a quota. G2/G3 remain PARTIAL and `project_complete:false`.

## Actual behavior and accepted scope

`PlacedSession._evaluate` now reads `scripts\hero.scr` `Default` through the existing `read_hero_attributes` reader before page evaluation/publication, validates the seven core tags, and supplies their uppercase values as fresh `hero_sheet_parameters`. The retained member SHA is `a60c8930abf9efbd9363d9883595f4efadcbca8e749d6cf71890391af317e0c5`; all seven core values are5 and INTELLIGENCE5 joins the reused native945/946 observation. Configured-save INTELLIGENCE9 is no longer the fresh P382 input. Saved/resumed branches are outside the fresh condition and retain their prior semantics.

Two distinct ordinary OS children, PIDs21332/6388 with parent12864, returned0. In the fault child the ordinary startup auto-open hit the one-shot `HeroAttributesError` before any page was printed; the next `speaker` command internally retried `open()` in the same child, admitted page2033 `[2034,2036]`, and displayed choice2 reached page2037 `[2038,2040]`. The wrong-choice child closed through reply2034 at page2033 without entering2037. Raw stdout/stderr bytes and current source hashes are retained. The recorded affected regression is94 tests OK11.104s after the last product edit; this review did not rerun it.

Completed applies only to this narrow PORT_ONLY admission dependency: packaged fresh-Hero source consumption, fail-closed named refusal before page publication, same-child retry, first-request transition and wrong-choice close. No native fresh-save/captured/admitted/physical parity is claimed.

## Artifact audit and limits

The current `placed_session.py`, `hero_attributes.py`, `cs_dialogue.py` and `placed_terminal.py` hashes match the acceptance artifact; both retained stream files match their recorded SHA-256 values. The canonical finish-body hashes match the active reports after the workflow helper's trailing-whitespace strip. The 9/9 assertions are discriminating for the narrow page/fault/retry boundary, but they are not a complete fault-state proof: `no_page_after_fault` checks refusal-before-page ordering, `packaged_source_provenance` checks the configured snapshot identity rather than the consumed attribute value, and there is no `inspect` snapshot at the startup fault boundary. The retry command is `speaker`, whose implementation calls `open()`, not a repeated literal `open` command. The2550 in-process artifact separately records limited view/closed/committed/request/last-reply equality around a mocked reader refusal.

No physical `hero.scr` deletion/restoration, ambiguous-block/attribute matrix, owner-mismatch case, full OS-child owner/ledger/session equality at the fault boundary, native execution, paper, owner transfer, P618 visit, bow713/arrows919, equip/unequip, commerce, combat, new save schema or generalized characteristic/quest VM was obtained. Those stronger predicates are not accepted and do not block the next independent playable dependency. Optimization is UNMEASURED; no user-only action is required.

## Distinct successor — RE-C443 r1/G3/N3

C442 removed the fresh-Hero attribute admission gap, not the Kotar-paper prerequisite. C441's first missing predicate remains the exact authored source writer/owner state for `QST_1_0_1`: its73-file census retained eight Kotar->Hero `0x05000001` call-result nodes but did not resolve tag24 amounts, enclosing replies/guards, LastPhrase/LastAnswer writers or entry reachability. C443 must change method to an authored-entry/call-result graph and ordinary consumer, not repeat the bounded substring census or rename C441's accounting.

Baseline/review baseline2551; next2552; review by2554; N3:

1. **2552 — bind the exact Kotar producer graph.** Reuse C441's census, evidence940/945/946, the two retained Kotar `.cs` members and the existing evaluator. Resolve the eight call-result nodes' tag24 amount expressions, enclosing replies/complete guards, source-owner availability, LastPhrase/LastAnswer writers and reachability from the supported ordinary Kotar context. Retain a positive control. If no source-backed ordinary producer exists, request early review and close the negative honestly; never seed paper.
2. **2553 — implement only the proved authored transfer.** Bind `0x05000001` as `(source,destination,reference,amount)` per evidence940, correct the current reversed argument mapping and any directly affected bare-move caller, then execute the exact Kotar->Hero operation through the existing live owner and item validation. Publication must be atomic; wrong choice, absent source and repeat/re-entry must preserve or change only source-predicted state. No manual grant, new owner model, save schema or generalized VM.
3. **2554 — ordinary intended-consumer acceptance.** One distinct OS child starts at the supported fresh Kotar context, uses displayed choices for the proved paper transfer, prints the exact Hero `QST_1_0_1` owner row/reference/amount, closes/reopens without duplication, then selects ordinary P382 and reaches the page274 prerequisite through the authored guard. Retain PID/argv/return, raw streams, exact state/source/resource hashes and focused affected tests after the last edit.

No P382-to-P618 transfer, P618 local query/grant, bow/arrows, equip/unequip, commerce, combat, new save schema, native/captured/physical parity or optimization claim. C439 graphical proof, C426/P333, full P251 child55/Diary and native absent-root allocation remain parked.

## Archives and default handoff

Verbatim final r1 plan and pre-reset reports are archived as `reviews/archive/RE-C442/task-plan-r1.md` and `reviews/archive/RE-C442/iteration-reports-r1.md`. `closure.json` records `cycle_closed:true`, outcome`completed`, range2549–2551 and count3/10. Reporter inputs are `reviews/archive/RE-C442/reporter-inputs.json`; recovery preimage is `reviews/transitions/RE-C442-to-RE-C443.pre-transition.json`. The ready close receipt is `reviews/transitions/RE-C442-to-RE-C443.json`, written last after the new C443 report header is reset.

Default independently verifies the specialist bridge receipt/result and exact `@slow` invocation, records the completed review/pending state, runs `verify-transition`, aligns factual STATE/NEXT without rewriting owner edits, then `activate`. Dispatch and acknowledge one RE-C442 reporter before begin2552. No activation, reporter, RE begin, STATE/status/RESULTS_RU/product/test/evidence edit, game/debugger/input/capture, build/lint/test or git staging/commit is performed by this review.

Recommended sole Current NEXT: **RE-C443 r1/G3/N3 (baseline/review baseline2551; next2552, review by2554): bind and execute one ordinary source-backed Kotar->Hero `QST_1_0_1` transfer, then pass the P382 page274 prerequisite without seeding paper. PORT_ONLY. RE-C442 CLOSED COMPLETED at3/10; activation/reporter gate before2552.**

Unresolved blocker: no user-only action. The exact Kotar producer graph and live-Hero transfer remain unbound; C442's stronger fault matrix remains unaccepted and parked.
