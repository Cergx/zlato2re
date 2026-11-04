# RE-C149 r2 — close COMPLETED; ordinary locomotion is the next outcome

Decision: `close_completed`; `acceptance_met:true`; `cycle_closed:true`;
`project_complete:false`. G2, final revision 2, full cycle range **1635–1638**,
**4/10** starts, final interval **1/1** (1638), six ceiling starts unused.
1635/1636 remain canonically PARTIAL; 1637/1638 remain COMPLETED. No failed,
interrupted, research-only or unfinished start is present in the four canonical
start/report pairs. Original baseline 1634; final interval review baseline 1637.
The r1 revision did not close a cycle and receives no separate reporter.

## Independent assessment

Read AGENTS.md and the workflow protocol explicitly, then STATE/NEXT, LOOP,
GLOBAL, TASK_PLAN, REPORTS, workflow status, USER_ACTIONS, assignment and prior
review. Inspected 1638 evidence and report, the actual regression at
`tests/test_placed_dialogue.py:1446–1486`, both live session-input call sites,
`effect_status_notes`, the extracted `placed_reply_status` and its handler call.
Inspected the 1637 capture script, status JSON and window screenshot. File-only
path guarding, byte comparisons and SHA-256 verification were used for archives;
no product/harness/workflow command, test, build, formatter, game, debugger,
agent, staging or commit was run by this reviewer.

The live screenshot visibly names the close and `soul_povtor=2`; status.json has
that same line and `errors:[]`. The capture placed the actor at (103,122), then
used Tk `event_generate` to send `p` and `2` through the running viewer's event
loop. These are synthetic Tk events, **not proof of physical Win32 keyboard
input**. Teleport is valid isolation for status naming, not locomotion. The
screenshot is live widget evidence, not a native-game comparison.

1638 reproduces that exact close through a real packaged stored view: guardian
`L93_2.P292_Chernobogs_Guardian2`, l93_4, page 10082, reply 568,
`choose_placed_reply` then `open_placed_dialogue_at`, yielding `placed_close`.
The assertion composes `effect_status_notes(next_view)` through the same
`placed_reply_status` used by the live handler. It observes both closure meaning
and the carried variable-write name/value, rather than a synthetic status echo.
The test obtains session inputs from `placed_session_inputs('RL_5')` and asserts
the seed equals `PORT_ONLY_RANDOM_SEED`; current source declares 12345 as a
PORT_ONLY convention. This is not a native RNG sample, nor an independent
literal-12345 test. Source inspection confirms both live open and reply use the
helper; this headless test does not independently execute those nested handlers.
No stronger call-site mutation coverage is claimed.

Reported verification, not rerun here: suite **804 OK** (803 before), module floor
35→36; `--slice` unchanged. Corpus splits are reported unchanged because no
evaluator changed; they were not freshly recounted in this review. The small
pure-composer extraction is a justified observing seam, not a new subsystem or
new scripting behavior. The r2 target called this test-only; actual scope is
that extraction plus one behavioral regression and its runner floor.

## Verdict and limits

Both r2 acceptance items are met: the exact captured close/effect string is
pinned through the seeded stored view, and the existing live behavior is retained
with an observing regression. R1 explicitly selected this bounded residual;
there is no newly discovered cheap step that changes this verdict. Close
COMPLETED against r2, not against a retrospectively claimed all-anchor/native
acceptance. Keep the superseded r1 acceptance and its unmet per-anchor scope
visible in the immutable r1 review and plan archive.

Not done: live captures for 4456/5190/13764/10383, ordinary viewer-input travel to
the guardian, physical-input delivery in the 1637 capture, native thread-block
RNG recovery, other placed surfaces, native session/save/world parity. Tribe and
person-parameter effects remain recorded rather than modelled. G2 and the whole
project remain incomplete. These limits do not undo the narrower r2 outcome.

Operationally, 1635 found a real `--play` startup regression invisible to
`--slice`; 1636's no-progress harness and missing mover are not proof that the
product cannot move. The four starts are one dependent chain, but spending
another cycle on more naming/census pins would fragment the playable work.
Optimization **UNMEASURED**: there is no matched speed/cost baseline or proxy.
LOOP is not stale and remains unchanged. No user-only blocker; UA-C023-ATTACH
remains optional. Current native STOP/mode/ownership/input rules are unchanged.

## Successor: RE-C150 r1 / G2 / N3

Distinct outcome: reach the same guardian from the ordinary l93_4 startup using
supported viewer controls, without position assignment or injected movement
commands; open page 10082 and close reply 568 on that continuous live path.
Baseline/review **1638**, interval 0/3, next **1639**, review at completion of
**1641** at latest, hard ceiling 10 starts. This is a movement-to-dialogue
consumer join, not more status wording certification.

Diagnose the actual event/coordinate/state route first. Reuse the existing
Player/debug-step or supported movement path for this scene; a failed `gc`
search is not a required-input producer. Correct a harness issue in the harness;
change product only for an observed product defect. Then verify actual ordinary
viewer input, settled position, page/reply/effect status and continued input/Quit.
No whole movement subsystem, native parity or new pathfinder is required.
Detailed acceptance/boundaries are in the successor TASK_PLAN. Three dependent
starts are a budget, not three mandatory microtasks.

## Durable transition and parent handoff

The assignment names a closure under `reviews/transitions/`; to avoid a
self-hashing receipt, the closure is
`reviews/transitions/RE-C149-r2-to-RE-C150.json` and the separate ready receipt is
`reviews/transitions/RE-C149-r2-to-RE-C150.receipt.json`, written LAST. Its three
archive entries cover the final r2 plan, full REPORTS and closure; its
`closure_sha256` repeats the verified closure digest. The closure lists all four
archived canonical bodies, full range [1635,1638], start count 4 and final
interval count 1. Earlier r1 archives/receipt remain unchanged.

Archive-before-reset is mandatory. The assignment's narrow file enumeration
omits successor owner files, but AGENTS.md and the cycle protocol require the
strategist to prepare successor TASK_PLAN/GLOBAL/USER_ACTIONS and empty REPORTS
for a genuine close. This review performs only those required owner changes;
USER_ACTIONS is compacted to current useful guidance and unresolved IDs.

Exactly these 14 paths are written:

1. `reviews/review-RE-C149-r2.md`
2. `reviews/archive/RE-C149/task-plan-r2.md`
3. `reviews/archive/RE-C149/iteration-reports.md`
4. `reviews/archive/RE-C149/iteration1635-report.md`
5. `reviews/archive/RE-C149/iteration1636-report.md`
6. `reviews/archive/RE-C149/iteration1637-report.md`
7. `reviews/archive/RE-C149/iteration1638-report.md`
8. `reviews/transitions/RE-C149-r2-to-RE-C150.json` (closure)
9. `reviews/archive/RE-C149/reporter-inputs.json`
10. `AUTONOMOUS_RE_TASK_PLAN.md`
11. `AUTONOMOUS_RE_GLOBAL_PLAN.md` (current decision prepended; history retained)
12. `AUTONOMOUS_RE_USER_ACTIONS.md`
13. `AUTONOMOUS_RE_REPORTS.md` (reset only after verified archives)
14. `reviews/transitions/RE-C149-r2-to-RE-C150.receipt.json` (ready receipt last)

Parent: verify actual bridge role/identity/execution/usage/result, record its
actual agent_id, run `verify-transition` on the **.receipt.json** path, align
STATE's single Current NEXT, then activate that receipt. Dispatch one verified
C149 results reporter using `reviews/archive/RE-C149/reporter-inputs.json` and a
fresh parent-clock `recorded_utc`; acknowledge before 1639. Recommended STATE:
Iteration remains 1638; C149 CLOSED COMPLETED finalr2/4 starts (1635–1638);
C150 r1/G2/N3 baseline/review1638, interval0/3, next1639, review by1641;
ordinary-input movement-to-guardian outcome pending. Correct stale r1/N3/by1639
text in the current NEXT rather than carrying it forward. Preserve factual
history, Iteration1411, all lessons and all starts; reviewer does not edit STATE,
workflow-status, RESULTS_RU, implementation or evidence. No unresolved user-only
blocker and no new approval gate.
