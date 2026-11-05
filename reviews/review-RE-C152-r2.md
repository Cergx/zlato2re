# RE-C152 r2 interval review — revise_approach, same cycle open

**Decision: revise_approach; acceptance_met:false; cycle_closed:false; project_complete:false.** Retain all six canonical COMPLETED starts1659–1664 and original baseline1658. Select RE-C152 r3/G2/N3, review baseline1664, cycle6/10, new interval0/3, next1665, mandatory review by1667 or earlier achieved outcome. Four ceiling starts remain; N is a maximum, not a quota. No reset, new cycle, activation or closed-cycle reporter.

## Actual consumer behavior and four unchanged acceptance groups

Reviewed existing source, tests, product evidence1662/1663/1664, publication_fault.py/publication-fault.json and envelope.py/envelope.json. No game, debugger, harness, suite, build, formatter or workflow command was run. Mechanical archive/hash/accounting verification is separate from runtime acceptance. The assignment's assertion that every r1 demand is measured is not supported by these retained artifacts.

1. **Invocation/authored text — met for the selected default target.** The real `python -m replay.placed_terminal` child prints PORT_ONLY, seed12345, l93_4/(103,122), person `L93_2.P292_Chernobogs_Guardian2`, page10082, `Меня ждет суд... Меня ждет суд...`, `1. Какой суд?`, `2. *уйти*` and offered10086/568. See envelope.json lifecycle stdout. Source reuses configured save/session inputs, packaged level/script/text producers and shared page publication; the r1 CLI/fixture cutover is reported in product1662. No alternative evaluator is needed.

2. **Committed write, inspect, source-derived reentry and user-visible dismiss/exit — supported; shared lifecycle integration incomplete.** Lifecycle child pid19344 prints the568 close, inspect joins committed `soul_povtor:2.0`, and open shows authored10090/[568]. Dismiss-after-reentry child pid20208 prints dismissal, then page/published/closed_kind are null and the override remains2.0; exit0/empty stderr. EOF child pid17856 exits0. Accept the measured correction to r1: reentry is10090, not repeated close; preserve the old canonical reports unchanged and correct interpretation separately.

   **Code-read defect, not a reviewer runtime observation:** placed_terminal.py choose close/None branches (156–168) and dismiss (188–196) only clear terminal fields. They do not call `DialogueDelivery.close`/`dismiss_port_only` or send the clear header to `DialoguePresentation.receive`. Quit/EOF return without retirement. Consequently the existing shared delivery/presentation owner is not retired by those paths: a previously displayed shared content object remains while inspect says no page. The fields are omitted from inspect and retained observations, so the apparent join cannot prove their agreement. Use the existing shared lifecycle contracts; do not invent native admission/reset semantics. The alternate10133→568 effectless end sets `closed_without_page`, but run's result dispatch sends that dictionary to `_print_page`, which returns silently because view is None (307–323). Preserve this valid ending and expose its named result, rather than treating it as a page/refusal or dropping it.

3. **Named refusals — supported for malformed/unoffered/out-of-range inputs; full fault/restoration/source acceptance — not met.** Refusal child pid1036 records all three named refusals and final10082/empty overrides. It lacks immediate complete before/after snapshots per refusal. The fault wrapper fails the second publish before calling the real publisher; it feeds10086 twice through the ordinary run loop and the second succeeds. This is useful same-command recovery, but NOT the required exact-callable restoration before retry. publication_fault.py42–48 creates a NEW session and sends568 after assigning real_publish; the original session retries while `flaky` remains installed. The regression at test_placed_terminal.py140–164 likewise restores only AFTER both10086 commands finish.

   publication-fault.json13–16 labels final post-retry values (`soul_povtor=2`, page10133) as `committed_after_fault`/`page_after_fault`. Its retained stdout is only the final tail; there is no immediate failed-boundary snapshot, delivery/presentation join or exact restoration record. Do not quote those fields as evidence of withholding. `_publish` passes the LIVE presentation to the publisher; `receive` mutates its cache/content. [INFERENCE] An exception after that mutation can leave presentation changed even though `_publish` withholds delivery and terminal fields. The current pre-call failure does not exercise or disprove this risk. Finish private candidate publication at the owner boundary and observe complete state retention at the real edge.

   Missing-source child pid19900 uses `--level no_such_level`. The refusal actually says zero people at that target; it does not exercise unavailable required archive/member/text. Accept it as target-resolution refusal, not missing required-source/text proof. Exercise one actual required-source/text absence using existing guarded project-copy infrastructure, and restore the same bytes/path; never mutate authoritative inputs.

4. **Real process envelope — partly met; finite identity/pins — missing.** All five cases retain argv/stdin/stdout/stderr/exit; concrete pids are readable in declared_identity although each pid_declared field is null. This is real terminal execution, not the retired fixture. However level/target/seed/person are logical labels, not consumed source/session/product identities. envelope.py records no file/member/session hashes, pre/post pins, or unchanged source/save/checkpoint comparison. Add only the finite identities consumed by this route; no corpus recensus or old-cycle recertification. A pid parser repair is local harness housekeeping, not a standalone iteration or acceptance blocker by itself.

## Operational assessment and limits

R2 materially improves playable calculated dialogue: an operator can read authored lines, choose a reply, inspect its committed override, reopen the resulting source page, dismiss and exit without foreground input. It is not native actor admission, locomotion/proximity, timing/audio, RNG parity, variable/save/world persistence or end-to-end GoldenLand. G2 and the project remain incomplete. No optimization baseline/proxy was recorded; optimization UNMEASURED.

Fragmentation persists:1663 is process-envelope/test work, while1664 repairs closed_kind and a desktop-dependent suite after the main terminal work. The retained fault observer's misleading labels and the absence of full-owner snapshots let partial checks look complete. R3 bundles source/owner repair, immediate ordinary-consumer use, exact restoration/retry, finite pins and documentation in one connected outcome. Do not spend starts on another fixture, count floor, transcript filter or suite-only check.

C150/C151 remain CLOSED PARTIAL. Product1664's `845 OK` is parent-reported, not reviewer-run. The added skipTest calls occur AFTER `_run` has already launched the real Tk/input consumer; the mid-run intervention test has no added skip guard. INPUT_SAFETY.md58–65 calls refuse/admit counters offline, but their tests launch the tool. Thus post-run skips do not make the default suite background-safe or certify the missing C151 safety contract. Do not run that live-desktop module/full-suite route as background validation for C152. Use the foreground-free terminal regressions and actual terminal smoke; broader C151 remediation is not a new co-target or prerequisite. No claim of wrong-target input is made.

## Executable r3 direction and handoff

Finish the SAME four acceptance groups through the existing terminal owner: shared close/dismiss retirement and private transactional presentation, complete passive snapshots at refusals/fault, restore the exact callable BEFORE the same10086 retry in the same live session/handler, one actual required-source/text refusal/recovery, then a joined subprocess lifecycle with finite consumed-input/product pins. Retain the original four groups verbatim in the plan. Preserve supported alternate10133/effectless close and the corrected10090 reentry. No new evaluator, controller, input driver, fault API, native run or whole-subsystem prerequisite.

Archive the exact r2 plan and all six active start/report bodies before editing metadata. Disposition: `reviews/archive/RE-C152/revision2-closure.json` (superseded revision, cycle_closed:false). Recovery: `reviews/transitions/RE-C152-r2-to-r3.pre-revision.json`. Ready revision receipt LAST: `reviews/transitions/RE-C152-r2-to-r3.json`. Parent independently verifies the authentic specialist bridge, then runs verify-revision/revise, NOT verify-transition/activate. Pending status remains parent-owned. No reporter input: no cycle closed.

STATE alignment by default: keep Iteration1664, all history/lessons and canonical reports; replace stale Current NEXT `RE-C152 r1` with r3/G2/N3, baseline1658/review1664, cycle6/10, interval0/3, next1665/review by1667. Record supported user-facing behavior plus the specific publication/restoration/source/pins gaps above. Do not perpetuate the r1 repeated-close inference or r2 complete-acceptance/background-safe-suite overclaims. No user-only blocker; UA-C023-ATTACH stays optional/deferred; STOP/mode/ownership/role routing and LOOP unchanged.

## Modified paths (exhaustive)

- `reviews/review-RE-C152-r2.md`
- `reviews/archive/RE-C152/task-plan-r2.md`
- `reviews/archive/RE-C152/iteration-reports-before-r3.md`
- `reviews/archive/RE-C152/revision2-closure.json`
- `reviews/transitions/RE-C152-r2-to-r3.pre-revision.json`
- `AUTONOMOUS_RE_TASK_PLAN.md`
- `AUTONOMOUS_RE_GLOBAL_PLAN.md`
- `AUTONOMOUS_RE_USER_ACTIONS.md`
- `AUTONOMOUS_RE_REPORTS.md` (metadata/summary only; every start/report body retained)
- `reviews/transitions/RE-C152-r2-to-r3.json`
