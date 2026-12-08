<!-- re-reports {"cycle_id":"RE-C593","revision":1,"baseline_iteration":2683,"review_baseline":2683,"N":1,"execution_status":"bounded"} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2684, "iteration_id": "Iteration2684", "cycle_id": "RE-C593", "started_utc": "2026-12-04T20:06:15.621688+00:00"} -->

<!-- re-report {"iteration": 2684, "iteration_id": "Iteration2684", "cycle_id": "RE-C593", "outcome": "partial", "body_sha256": "8473285ed945c33b257891a6e0138a1578f1272ba5fe19c41304e9008bc471e2"} -->
C593/2684: graceful-detach continuation of the open combat (no launch, no reload, no entry Space); capture one Ilon retaliation with a target→handle→resource→addend join.

Prep: instance stop.request + exit-0-on-stop in Observe.cs (x86 recompile, fixture preflight green); exact drive.detach_observer_proc (STOP → DETACHED → exit 0 → DR readback → target alive) wired into live stop_observer including finally, no terminate(); read-only pre-attach DR gate. Test-process proof before game input: READY, INSTALL, graceful detach with clean DRs and live victim. Full battery 0 failures, pins bound at 8bb0b2874.

Session (4.889 s, zero launches): resumed PID 25728; combat admitted (flags 2114, AP 14, lives 80/44/61, bar MAD 6.795). Zero gestures, zero keys, no Space. First blocker at observer attach: Install refused live breakpoint debris (DR0=Call) left by C589's terminate(); zero ARM records. The pre-attach gate had passed — post-hoc analysis proved why: 64-bit GetThreadContext on WOW64 fills the 64-bit layout, so the 716-byte x86 readback was all zeros (vacuous). Same threads via Wow64GetThreadContext show the real armed DR0. This retracts C591's 20/20-clean claim and the DR-clean parts of earlier battery verdicts (INSTALL-arm parts stand). No shots, no retaliation join. Game and DXWnd left open, saves/census unchanged, no observers running, terminate() never used live.

Offline only after the session: sampler fixed to Wow64GetThreadContext; stop control now asserts terminate-leaves-DRs-set (poison proven); detach control asserts dirty-while-attached then clean (detach really clears); fixed gate refuses on the game debris naming tid+DRs (read-only, no input). Battery re-green, pins rebuilt. A future grant still needs authorized DR clearing (or game restart) before any attach can succeed. No port gameplay/admission/PORT_ONLY/parity/speedup. Evidence: evidence/product-iteration-2684.json. Token counts unavailable. Closing time measured separately to canonical finish.
<!-- /re-report -->
