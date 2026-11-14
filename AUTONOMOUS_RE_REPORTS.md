<!-- re-reports {"cycle_id":"RE-C238","revision":1,"review_baseline":2004,"N":3} -->

# Active autonomous RE iteration reports

RE-C238 r1/G1/N3 — native farewell-close persistence join via read-only save diff.
Baseline/review2004;cycle0/10;next2005;review by2007/before2008.
RE-C237 CLOSED PARTIAL; starts2002–2004/canonical reports
preserved verbatim in reviews/archive/RE-C237/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C237 reporter.
Pre/post-close saves around the 1999 route with close-window Server
samples, read-only diff through existing BT_* decoders or documented ABSENT, plus one
observed port-side persistence consequence;
debugger attach/INT3, any memory text scan, raw heap-address reuse and any panel chase forbidden.
Dynamic envelope: operator-desktop-resumption-20261113.
STOP/mode/owner/roles unchanged; only the operator clears STOP.
No user-only blocker; optimization UNMEASURED;project_complete:false.

<!-- re-start {"iteration": 2005, "iteration_id": "Iteration2005", "cycle_id": "RE-C238", "started_utc": "2026-11-14T21:03:17.227147+00:00"} -->

<!-- re-report {"iteration": 2005, "iteration_id": "Iteration2005", "cycle_id": "RE-C238", "outcome": "partial", "body_sha256": "a6ddf3250090ecba9d0daa0c08297b1ad8cf3cb3d35017ae7cb0c0ffad94de9a"} -->
# Iteration2005 — post-close quicksave is real; pre-close snapshot missing (partial)

Native PID3816 reproduced the close and sent F5 after the farewell click. The HUD showed `Игра сохранена`, and the harness preserved `game-artifacts/Saves/slot0.sav` (159,305 bytes), copied to `runs/iteration2005-c238/post_close.sav`. Server generation reached4 with an empty D_Say list.

No pre-close snapshot was captured, so no diff yet. Cleanup true; no owned process; no debugger/scan/heap reuse. Next run must F5 and copy slot0 before the close, then F5 and copy again after it. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2006, "iteration_id": "Iteration2006", "cycle_id": "RE-C238", "started_utc": "2026-11-14T21:07:19.012774+00:00"} -->

<!-- re-report {"iteration": 2006, "iteration_id": "Iteration2006", "cycle_id": "RE-C238", "outcome": "partial", "body_sha256": "67a10d98cb86d6dde39c31b279273abcb632540faee2e88e19544fe585195671"} -->
# Iteration2006 — the reward is already persisted before the close (partial)

Native PID9136 produced two same-process quick saves: `pre_close.sav` (159,522 bytes, valid header) taken on the farewell page before the close click, and `post_close.sav` (159,586 bytes, header copied mid-write and invalid) taken after the close.

Both decoded worlds contain the bracelet (kind25/reference1019/amount1) and `L1_Svetlograd_s1_MainQuest=1`. The close itself therefore adds **no decoded owner/quest delta**; the reward was persisted at or before Page15151 entry, not on the farewell click. The 4017 differing world bytes are not in the decoded wallet/quest fields.

Next: save at Page12711 before the branch click to locate the exact persistence edge. Cleanup true; no owned process; no debugger/scan/heap reuse. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2007, "iteration_id": "Iteration2007", "cycle_id": "RE-C238", "started_utc": "2026-11-14T21:11:46.271881+00:00"} -->

<!-- re-report {"iteration": 2007, "iteration_id": "Iteration2007", "cycle_id": "RE-C238", "outcome": "partial", "body_sha256": "2a11d2c99bf7996490ab2cadcba40bb582b2bbd6c8c70fa4a63ba1630da783a1"} -->
# Iteration2007 — reward persists before the reply1 branch (partial)

Native PID16040 captured `mid_close.sav` on Page12711 (generation2, before the branch click) and `pre_close.sav` on Page15151 (generation3, before the close). Both are159,522 bytes and both decode to wallet `[[18,812,1000],[25,1019,1]]` with `L1_Svetlograd_s1_MainQuest=1` and `ZLATO_state=1`.

The reward therefore persists at or before Page12711, not on the farewell close; the branch page and close add no decoded owner/quest delta. The post-close snapshot was cut off by cleanup.

C235's port commits the reward and quest on the close reply, so its persistence timing is later than the native save. Pinpointing opening vs first-reply needs one save at generation1; that is outside C238's three-start budget. Cleanup true; no owned process; no debugger/scan/heap reuse. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
