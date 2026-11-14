<!-- re-reports {"cycle_id":"RE-C238","revision":2,"review_baseline":2007,"N":2} -->

# Active autonomous RE iteration reports

RE-C238 r2/G1/N2 — native farewell-close persistence join via read-only save diff, SAME outcome/method.
Baseline2004/review2007;cycle3/10;next2008;review by2009/before2010.
THREE PARTIAL2005–2007 starts/reports below preserved byte-verbatim. Original1
partial (three owned-process runs with cleanup, only 2006 a valid pre/post pair
with invalid mid-write post header); original2 partial (close+branch deltas
bound ABSENT, opening-vs-first-reply edge unmeasured); original3 unmet
(no port consequence, no product).
2005 proved the post-close F5 save real (159,305 bytes, HUD notification);
2006 proved the reward predates the close (pre159,522 valid, both bracelet
kind25/ref1019/1 + MainQuest1, close delta ABSENT); 2007 proved the reward
predates the reply1 branch (Page12711/Page15151 both 159,522 bytes, identical
wallet/quest, branch+close add no delta). C235 port close-commit is later
than native persistence. R2: one gen1/opening save resolves the edge, then
the minimal port timing consequence with affected-scope tests.
Prior r1 plan and pre-revision REPORTS archived verbatim before metadata
changes under reviews/archive/RE-C238/; revision1-closure.json says
cycle_closed:false. No reset, reporter, cycle rename or closed-cycle
activation. Parent verifies specialist/verify-revision, aligns sole compact
NEXT preserving Iteration2007/history/lessons/ALL2005–2007 accounting,
then revise NOT activate before2008. Dynamic envelope:
operator-desktop-resumption-20261113; debugger attach/INT3, text scans,
heap-anchor reuse and panel chase forbidden. No second extension.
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

<!-- re-start {"iteration": 2008, "iteration_id": "Iteration2008", "cycle_id": "RE-C238", "started_utc": "2026-11-14T21:22:02.969887+00:00"} -->

<!-- re-report {"iteration": 2008, "iteration_id": "Iteration2008", "cycle_id": "RE-C238", "outcome": "partial", "body_sha256": "7029b751a46be4f0e907667328258910b06f028ecf8bcba16ab65c9064c0028f"} -->
# Iteration2008 — in-dialogue F5 does not write; pre-close state unavailable (partial)

Native PID17308 sent F5 at the opening page (generation1), at Page12711 before the branch, and at Page15151 before the close. All three copied saves are **byte-identical to the pre-existing baseline slot0** (`6c838fdb…d3438`, 159,522 bytes). F5 therefore does not write while a dialogue page is open; the copies are baseline contamination, not native pre-close states.

This corrects the r1 interpretation: 2006 pre_close and 2007 mid/pre_close are baseline copies. Only post-close F5 writes a native save (2006 post 159,586 bytes, header copied mid-write; 2005 post 159,305 bytes valid). No valid native pre-close state exists, so the opening-vs-first-reply persistence edge cannot be resolved by this method, and the port close-time commit cannot be moved on evidence.

No product change. Cleanup true; no owned process; no debugger/scan/heap reuse. C238 r2 should close partial; the quick-save method is materially invalid for in-dialogue snapshots. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
