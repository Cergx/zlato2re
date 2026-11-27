# RE-C360 final r1 review — CLOSED COMPLETED (PORT_ONLY graphical Journey)

**Decision: `close_completed` → RE-C361 r1/G4/N3.** Baseline 2252; one durable `completed` start/report at 2253, interval 1/3, cycle 1/10. No failed, interrupted or unfinished starts. Early review is warranted because the declared graphical consumer outcome is achieved, not because N is a quota. G5 remains PARTIAL and `project_complete:false`.

## What actually plays

- Production `input_play.main` admits `DEBT_REPAID_PROFILE` for `l10_2`; `play` recognises the same profile in its explicit `l10_2` resume branch. The Journey opener creates one nonwalking `l10_2(247,129)` `PlacedTerminalSession(allow_tk=True)`, calls `session.resume(..., payload=...)`, and never installs a walker or moves the scene/player.
- The shared panel renders the packaged static frame, opens the restored debtor through `session.open()` under transition snapshot/restore, and retains normal visible reply publication. Every walker-dependent visible action refuses without changing session state.
- A distinct real-Tk `--play l10_2 --resume-checkpoint` process restored the exact schema24 entry, Hero `812×1495 + 532×1`, `L11_Turbern_Capital_n3_GetMoney=1.0`, `Kredit=3.0`, sole P543 `MON_1_0_1=5`, and ordered `L10_money` pair. It published 16934 `[16935]`; one foreground-gated pointer click on the visible reply closed with no owner, scalar or request delta.
- The held real-Tk panel first reached ordinary paid/no-collection owner995/Kredit2 through C354/C356/C357. Visible wrong-request and reached wrong-entry Loads preserved panel identity, selected path, session state and input hashes. Valid retry restored owner1495/Kredit3 and the same offer. Open-page Save refused; after the real reply, visible Save wrote 2417 bytes byte-identical to the earned input.
- Visible Load/Save reuse the already-read payload and strict schema24 codec. `PlacedSession.resume(..., payload=...)` still calls `placed_checkpoint.resolve_path()` and enforces the byte bound, so the optimization does not open an outside-project path.

## Evidence, verification and limits

Reviewer matched the fresh/held manifests, wrong-entry input, earned/saved bytes, screenshots and regression log to `evidence/product-iteration-2253.json`; inspected the production dispatch, panel/open/save/load paths, strict resume boundary and focused child-process regression; and read the retained before/after state pairs. The canonical finish-body digest matches `re_workflow.finish`'s stripped-text hash. The recorded 225-test pass and 676.924 s duration are product verification, not reviewer reruns or an optimization benchmark. Optimization UNMEASURED. No reviewer runtime, tests, build, game/debugger work, staging or commit.

Completed applies only to C360's declared PORT_ONLY calculated Journey consumer. No native/captured parity, actor/XY/scene movement, generalized travel, graphical earning from an unloaded session, creditor report-back, installed Diary/quest VM, commerce, new producer/schema or whole-game completion is claimed. The remaining gap is player-facing acquisition: a graphical user still needs an externally earned schema24 file to enter this panel.

## Successor — RE-C361 r1/G4/N3

Earn and close the same repayment through one production nonwalking graphical debt Journey, without a pre-earned checkpoint. Reuse the existing calculated l10_1 Commander context and the already supported `PlacedTerminalSession` methods for Commander7629, P543 payment, exact SEF travel, D551 assignment, reverse travel and P552 collection. The concrete omission is the panel carrier: its nonwalking predicate and renderer are tied to `l10_2`, and `Take selected exit` currently refuses instead of calling the existing exact `travel_to`.

Add one explicit debt-Journey context beginning at `l10_1(210,125)`. Keep the mode explicit across level changes rather than inferring it from the current level. Render packaged frames where `.lvl` exists; for SEF-only `l10_1_4`, present an explicitly labelled source-bound terminal view without inventing scene geometry. Let the existing exit selector invoke exact nonwalking `travel_to` under snapshot/restore; all walker-dependent actions remain refused. Do not add a second persistence path or widen schema24.

Acceptance must drive the real panel from an ordinary unloaded session through the authored route, use visible reply controls, preserve the exact owner/ledger/scalar/request transitions, and Save the closed result as schema24. A distinct production graphical resume must consume those exact bytes and play 16934/16935 without regrant. Direct session calls may support diagnostics and refusal controls, but are not intended-consumer acceptance. This connects existing producers, travel, dialogue and persistence; it is not another checkpoint-proof finalizer or a request for an entire subsystem.

## Exact default sequence and STATE alignment

1. Verify the strategist bridge receipt/result and bind its run ID, then run:
   `python tools/re_workflow.py verify-transition --receipt reviews/transitions/RE-C360-to-RE-C361.json`
2. Align factual STATE/NEXT without rewriting owner files, then run:
   `python tools/re_workflow.py activate --receipt reviews/transitions/RE-C360-to-RE-C361.json`
3. Dispatch and verify one closed-C360 `re-results-reporter`; acknowledge only after its block passes:
   `python tools/re_workflow.py reported --cycle RE-C360`
4. Re-read live STOP/owner/workflow/NEXT. The exact next substantive command is:
   `python tools/re_workflow.py begin --iteration 2254`

Keep `Iteration: 2253`, mode, STOP, owner, roles and all prior records. Add C360 CLOSED COMPLETED (PORT_ONLY graphical Journey; one completed start; reporter pending until acknowledged). Replace the sole NEXT with: **RE-C361 r1/G4/N3 — next 2254, review by 2257: earn and close Ketil's repayment through the production nonwalking graphical Journey, then Save/resume schema24 without regrant (PORT_ONLY).**

## Closed-cycle reporter inputs

- `reviews/archive/RE-C360/task-plan-r1.md`
- `reviews/archive/RE-C360/iteration-reports.md`
- `reviews/archive/RE-C360/closure.json`
- `reviews/review-RE-C360.md`
- `evidence/product-iteration-2253.json`
- `runs/iteration2253-c360/fresh-real-tk.json`
- `runs/iteration2253-c360/held-real-tk.json`

No unresolved blocker and no user-only action. UA-C023-ATTACH remains optional/deferred; UA-OMO-VERSION is fulfilled.
