<!-- re-reports {"cycle_id":"RE-C017","revision":2,"review_baseline":965,"N":4} -->

# Active autonomous RE iteration reports

RE-C017 revision2, G2, baseline/review baseline965, N=4 maximum unique starts including failures/interruption: one actor-reference→admitted-open→required-input producers→actual existing dialogue consumer outcome. Reuse943 and931/933/934; integrate only supported inputs, with consumer verification as acceptance. Checkpoints are dependent work, not four one-query tasks.

C016 revision1 closed partial at Iteration965, 1/1; its canonical iteration outcome remains research-only. No gameplay or native behavior was added. Exact final plan/reports/closure are preserved under `reviews/archive/RE-C016/`; detailed acceptance/corrections: `reviews/review-RE-C016.md`. C015 remains completed and C014 partial.

C017 remains active and open, counted0/4; next eligible Iteration966. No iteration started by this workflow correction and no report was deleted/reset. Revision1/report-header snapshots and superseded-before-iteration closure (0 starts) are under `reviews/archive/RE-C017/`; correction note/receipt: `reviews/strategy-correction-RE-C017-r2.md`, `reviews/transitions/RE-C017-r2-correction.json`. Historical C016→C017 activation receipt is retained unchanged; C016 reporting is already acknowledged. No re-activation, new cycle or reporter for this revision.

Only default appends canonical starts/outcomes; only slow archives/resets reports.

<!-- re-start {"iteration": 966, "iteration_id": "Iteration966", "cycle_id": "RE-C017", "started_utc": "2026-10-16T22:10:01.153429+00:00"} -->

<!-- re-report {"iteration": 966, "iteration_id": "Iteration966", "cycle_id": "RE-C017", "outcome": "partial", "body_sha256": "c73a3b3bbab97efc5f71fba5c310d4d45e53a650e198f2b2515fb1cc2143d297"} -->
Iteration966 | RE-C017 r2. Intended outcome: connect L1_3 Kotar's declared dialogue reference and guarded caller to the existing strict consumer. Result: one placed SEF actor's scr_dialog matched the core.scr RS_IsPersonExistsI guard and RS_StartDialog target/key, resolving to the exact Kotar CScript; the port loader now fails closed on mismatches. The actual Tk consumer calculated initial generation1, phrase 0x40A2/reply 0x3551 via explicit Start admitted Kotar. This is PROVEN_STATIC source association and PORT_ONLY admission, not observed native trigger firing, placement, natural interaction or actor identity. No reply/equipment effect was tested. Verification: 21 strict CScript tests and 9 checkpoint tests pass; screenshot inspected, own Quit clean. Evidence: evidence/product-iteration-966.json and runs/iteration966-actor-trigger-binding/gui/. Next: trace only the exact core.scr load/runner edge into existing dispatcher evidence. Usage/time unavailable.
<!-- /re-report -->

<!-- re-start {"iteration": 967, "iteration_id": "Iteration967", "cycle_id": "RE-C017", "started_utc": "2026-10-17T01:30:27.659478+00:00"} -->

<!-- re-report {"iteration": 967, "iteration_id": "Iteration967", "cycle_id": "RE-C017", "outcome": "research-only", "body_sha256": "0e86e15471699b77e2eb440db5e151fccf725650c6cf8940399ef1bfa4822fda"} -->
Iteration967 | RE-C017 rev2 | research-only. Intended outcome: determine whether the existing L1_3 core-script load/post-load path directly reaches its guarded `RS_StartDialog` entry. Reused Iteration966's static source binding and products862/861. A bounded read-only decompile confirms the generic map transition parses `%s\\scripts\\core.scr` into server state, then `FUN_14034d3c` iterates loaded records and forwards each `+0x5e0` field through opaque host callback slot `DAT_140891bc+0x98`. That callback body does not directly read the parsed core pointer or call `RS_StartDialog`/OpenDialog; indirect downstream execution remains unresolved. `%s` selection and actual L1_3 gate evaluation are unproven. No production behavior or native observation added; explicit port Start remains PORT_ONLY. Verified using `tools/ghidra/run_readonly_project_copy.py --run-id iteration967-core-script-dispatch --project-name srv_p3 --script-name DispatchDump.java --address 0x14034d3c`; positive result and disposable-project/process cleanup recorded in `runs/iteration967-core-script-dispatch/`. Evidence: `evidence/product-iteration-967.json`. Next: Iteration968 trace the parsed core object's actual consumer and determine whether any reachable runner evaluates this L1_3 entry and dispatches the existing dialogue bridge. Measured usage/time unavailable.
<!-- /re-report -->
