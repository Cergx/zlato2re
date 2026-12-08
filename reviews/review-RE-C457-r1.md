# RE-C457 r1 final review — CLOSED COMPLETED for the narrow exact reward guard and terminal continuation; select RE-C458

**Decision: `close_completed` → RE-C458 r1/G5/N3.**
`acceptance_met:true` and `gameplay_target_met:true` only for the assigned exact
Commander reward-command guard plus both earned terminal continuations through
authored close/reopen without duplicate reward. `strict_harness_acceptance_met:false`,
`full_identity_state_resource_equality_met:false`, `cycle_closed:true`,
`project_complete:false`. Baseline/review baseline2585; starts2586–2588,
3/3 interval and3/10 cycle. All three canonical outcomes are `completed`; no
failed, interrupted or unfinished ID exists. Seven unused ceiling starts do not
transfer. One C457 reporter is required after verified C458 activation.

## Actual behavior retained

Iteration2586 bound reply7646's sole packaged item command to command ID
`83886084`, person `Hero`, item `SWR_1_02_1`, amount1, direction `in`, no source,
on page8390 in member
`scripts\dialogs\l10_1\l10.p540_turbernian_commander.d540.age.cs`, SHA-256
`84abe1c3af09de0fbbe529d3976a6dd5ebd156a382f6e23b877353c01ca402c8`.
The current broad guard was reproduced suppressing an unrelated source-less
MON_1_0_1 grant: one intended red control failed.

Iteration2587 changed
`replay/placed_session.py::_owners_after_item_commands` to require the exact
member, page8390, cardinality one, command ID/person/item/amount/direction and
absent source, in addition to the earned resumed/post-8390/L11=2 context. The
exact reward remains suppressed; an unrelated item and unrelated amount now
survive. Owner and effect preparation still precedes publication/install.
Recorded checks, not rerun: focused `2 OK7.595s`; shared C456+C455
`2 OK36.145s`; evidence failures0.

Iteration2588 used parent19736 and distinct Tk children9004/24100. Both exact
C456 second-generation schema26 documents restored page-free and followed the
real controls:

- branch7634: `7646→7634→10433→7637→7640`, dismiss, reopen Commander7644;
- branch7635: `7646→7635→7648→4526→placed_close`, reopen Commander7644.

At every retained Tk event the complete recorded owner object, committed map
`L06=41/L11=2/L12=1/L13=1`, ordered P251 request pair and sole P543 MON5 ledger
row are equal to the restored baseline. Hero remains money812=995 and
sword532=2. Handler sequences are exactly `[7646,7634,7637]` and
`[7646,7635,4526]`; both inputs retain their exact SHA-256 values. Commander
reopen shows no regrant. Branch7634 clears `last_reply` on dismiss; branch7635
retains4526 at reopen and clears it on final dismiss, with no owner/progression
delta. Recorded ordinary CLI checks completed both routes with five inspected
rows each; the test's wrong `choose 99` refusal preserved the compared owner and
the one source-document hash. Recorded checks, not rerun: focused
`1 OK26.545s`; shared `3 OK22.149s`; evidence failures0.

## Corrections and remaining risk

The narrow outcome is accepted; the broader plan wording is not:

- The retained discriminating unit test covers the exact tuple, unrelated item
  and unrelated amount. It does not independently retain the planned fresh,
  sourced-transfer, wrong-branch, wrong-L11, non-resumed or mixed/duplicate
  matrix.
- Tk artifacts retain complete owner dictionaries and dialogue/selector state,
  not the live inventory rows/recipients/detail/40-unit widget capture required
  by the plan. CLI assertions compare owner reference/amount pairs only.
- The CLI test uses `capture_output=True,text=True` and does not retain raw
  stdout/stderr bytes, CLI PID/argv/cwd/return, ordered command log or prelaunch
  full source/resource/document hash set. The manifest records only Tk child
  PID/argv/cwd, handler/events, document hashes and CLI row count.
- Wrong-reply preservation is narrower than planned: it compares
  `current_owner` and one source file. It does not compare the full session or
  both branch documents. For branch7635 the extra command follows
  `placed_close`, so the refusal is the no-page guard rather than an unoffered
  reply on a terminal page.
- Terminal-close Save/Load remains unsupported. No new save schema, post-terminal
  checkpoint, equipment/use/drop/transfer, native/captured/physical parity,
  P251 child55/Diary, P333, P382/P618 or whole-game completion is claimed.

All behavior remains production-Tk/ordinary-CLI PORT_ONLY with real widgets,
programmatic events and mocked mainloop. No repeated equivalent failure or
measured performance bottleneck occurred. Optimization is UNMEASURED; test
timings are correctness results, not benchmarks.

## RE-C458 r1/G5/N3 — persist and independently resume both terminal Commander outcomes

C457 leaves one concrete playable continuity gap: both terminal routes work in
memory, but the earned sword cannot yet be saved after the terminal successor
and independently resumed. Select that connected writer/reader/consumer outcome,
not another provenance-only tail. Baseline/review baseline2588; **N3: starts
2589–2591; review by2591**:

1. **2589 — bind the terminal checkpoint and reproduce refusal.** From each exact
   C457 input, capture the complete named state at terminal close and after
   dismiss. Bind the source-supported terminal identity and exercise ordinary
   Save to show the present refusal. Add discriminating wrong-context and
   altered-document controls; retain the red baseline and exact source/resource/
   document hashes.
2. **2590 — implement the smallest strict terminal writer/reader.** Reuse the
   existing checkpoint/session/Tk/CLI seams. Preserve the exact earned owner,
   committed map, ordered requests, P543 ledger, walker, capital identity and
   source/resource identity. Add a distinct strict profile or schema only if the
   existing codec cannot represent the terminal boundary. Keep all preparation
   before install, wrong/altered Load atomic, and C457 schema26 inputs immutable;
   no manual reward seed or owner clamp.
3. **2591 — intended-consumer acceptance.** Drive both branches through terminal
   close, invoke visible Save to distinct strict documents, prove held wrong-
   branch/altered refusal with full session/view/path/both-file preservation and
   unchanged valid retry, then use distinct fresh graphical and ordinary CLI
   readers. Require page-free restore, exact owner/inventory/committed/request/
   ledger/walker/resource equality and Commander reopen without regrant. Retain
   raw CLI streams, PID/argv/cwd/return, ordered commands and prelaunch hashes.

Reuse C457 documents, exact guard, `_owners_after_item_commands`,
`tests/test_c457_reward_guard.py`, the C386 viewer/panel tools and strict
post-8390 codec. No native/captured/physical parity, equipment action, new
launcher/viewer/owner model, full-route substitute, aggregate suite or
optimization claim. Authoritative, legacy and base roots remain immutable. No
user action is required. G1/G3/G5 and `project_complete:false` remain
PARTIAL/incomplete.

## Archives and default handoff

Verbatim final plan and pre-reset reports are
`reviews/archive/RE-C457/task-plan-r1.md` SHA-256
`c34f480d852ce658a36b18ea80373b8ed11855bf83f0bdbde7395fcecdbc3afb`
and `reviews/archive/RE-C457/iteration-reports.md` SHA-256
`2cb723b58b4a76bfbfc736a918112467492216b1babe317d0c4adc86f0156a98`.
`reviews/archive/RE-C457/closure.json` records the completed narrow outcome,
range2586–2588 and count3/10. Recovery preimage:
`reviews/transitions/RE-C457-to-RE-C458.pre-transition.json`. Reviewer
verification: `reviews/archive/RE-C457/review-verification-r1.json`.
Reporter inputs: `reviews/archive/RE-C457/reporter-inputs.json`. Ready close
receipt LAST: `reviews/transitions/RE-C457-to-RE-C458.json`.

Default independently verifies the authentic specialist bridge receipt/result,
binds its run ID, runs `verify-transition`, aligns sole STATE/NEXT without
rewriting owner edits, then runs `activate`. Dispatch and acknowledge one C457
reporter before begin2589. Preserve starts2586–2588, all three completed
outcomes, immutable finish/evidence bytes and all archives. This review ran no
test, build, formatter, game, debugger, input, capture, activation, reporter,
agent or git mutation.

Recommended sole Current NEXT: **RE-C458 r1/G5/N3 (baseline/review baseline2588;
next2589, review by2591): bind and reproduce the post-terminal checkpoint gap,
implement the smallest strict writer/reader for both Commander terminal
outcomes, and verify held refusal/retry plus distinct fresh Tk/CLI resume with
exact state conservation and no regrant. PORT_ONLY. RE-C457 CLOSED COMPLETED
at3/10 only for exact reward discrimination and terminal close/reopen;
activation/reporter gate before2589.**
