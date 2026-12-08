<!-- re-reports {"cycle_id":"RE-C591","revision":1,"baseline_iteration":2682,"review_baseline":2682,"N":1,"execution_status":"bounded"} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2683, "iteration_id": "Iteration2683", "cycle_id": "RE-C591", "started_utc": "2026-12-04T19:21:15.171890+00:00"} -->

<!-- re-report {"iteration": 2683, "iteration_id": "Iteration2683", "cycle_id": "RE-C591", "outcome": "partial", "body_sha256": "ecc4fa40a88f6e628b1aa9957e7193afe5ab72ee94049fd0a03440ccdd8f55e5"} -->
C591/2683: continue the open C589 combat in place (no launch, no reload, no entry Space); capture one Ilon retaliation with a target→handle→resource→addend join.

Prep: ammo_unknown verdicts (confirmed hit + unknown count = accepted-ammo-unknown; unknown + no confirmed result = unconfirmed; sent click never resent), live-combat admission (party, Ilon, hero AP, rendered bar), carried-shot entry (2 spent, at most 3 more, 2 reentries). Full battery 0 failures: 17 strike branches, 11 resume tests, spawn/stop checks, pins bound at 06362ebcb.

Session (4.611 s, zero launches): resumed PID 25728 in place; live combat admitted (hero flags 2114, AP 14, lives 80/44/61, bar MAD 6.795). Zero gestures, zero keys, no Space — the continuation design held. First blocker at observer attach: Observe.Install refuses threads with live breakpoint state, and C589's observer was killed via terminate() so its DR cleanup never ran; the attach died before READY with zero ARM records. Post-hoc read-only sample shows 20/20 game threads clean now; the disappearance mechanism is unproven and retry is forbidden. No shots, no hostility probe, no retaliation join. Game and DXWnd left open, saves/census unchanged, no observers running.

Implication for a future grant: the observer needs graceful shutdown (STOP-file → detach path with DR cleanup) or pre-attach DR clearing; Install's guard is correct but fatal on debris. No port gameplay, admission, PORT_ONLY behavior, parity or measured speedup. Evidence: evidence/product-iteration-2683.json. Token counts unavailable. Closing time measured separately to canonical finish.
<!-- /re-report -->
