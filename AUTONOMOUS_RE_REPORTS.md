<!-- re-reports {"cycle_id":"RE-C644","revision":1,"review_baseline":2953,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2954, "iteration_id": "Iteration2954", "cycle_id": "RE-C644", "started_utc": "2026-12-22T07:34:50.527887+00:00"} -->

<!-- re-report {"iteration": 2954, "iteration_id": "Iteration2954", "cycle_id": "RE-C644", "outcome": "completed", "body_sha256": "350336105aebe45e3b09f5df23e512cf6a7f3133097326522f5cb34ed18e6211"} -->
RE-C644 r1, iteration 2954 (first start: 2797 audit + single-factor discriminators).

Audit: re-read of the retained 2797 frame under the canonical attribute order
shows the current port matches it exactly; the 2797-vs-E2 factors are level
20/7, raw con 8/10 (displayed 12 both) and worn set 9 records / {6,76}.

Variants crafted from E2 (save_editor) and re-read before loading, then
pre-registered (runs/re-2952/r1-2954-preregistration.json, rival tuples
computed by the port's readers): W1 level 20, W2 con 8, W3 full worn set,
W4 con 13, later W5 = full worn set at con 8 (displayed 12). Six fresh loads
through the proven picker route, sheet level/con confirmed on the frame before
each readout, W3 repeated as a fresh load (identical).

Results: W1 [8,12,20,14,9,9,11]; W2 [8,10,20,14,7,9,11]; W3 [8,14,20,14,7,11,11]
(repeat same); W4 [8,15,20,14,7,9,11]; W5 [8,12,20,14,7,11,11]. Level, raw con,
displayed con and passing/failing are each refuted as the discriminator; the
worn-set composition is the only remaining factor (bagged 297 applied in every
full-set cell 2797/W3/W5, never in a minimal-set cell) but the exact rule is not
bound. F5 in W5: 297 stays bagged in the resave while its row applied. The
port's failing-bag rule and its worn-only arm are each refuted by different
cells; worn 381 never applied natively though the port applies it.

No exact bind, so no effect-path change landed; the boundary is recorded.
<!-- /re-report -->

<!-- re-start {"iteration": 2955, "iteration_id": "Iteration2955", "cycle_id": "RE-C644", "started_utc": "2026-12-22T08:00:59.120773+00:00"} -->

<!-- re-report {"iteration": 2955, "iteration_id": "Iteration2955", "cycle_id": "RE-C644", "outcome": "completed", "body_sha256": "a2ec8341909939a2efed5754f8d7eec9037e0242748b92a4c969f73b75b2d020"} -->
RE-C644 r1, iteration 2955 (narrowing the worn-set enabler).

Two P2 load attempts failed to load (proven by a verified F5 showing the old
state); after verifying each step's frame the loads became reliable and the
cells are valid.

Bracketing by fresh loads: P2 worn {265,233,155,702} -> 297 absent;
P3 worn {922,381,236} -> 297 PRESENT; then single records: 236 -> absent,
381 -> PRESENT, 922 -> absent.

Joined rule: bagged 297's rows appear exactly when 381 is worn (and the con
gate passes); it is consistent with every retained V/E cell (V2 native
[8,10,20,14,9,9,11] with 381 bagged). Worn 381's own rows never appear
natively. The paired-cell scan hypothesis is named but not proven, so no fix
lands (a 297/381 special case would be exemplar fitting).

Session closed (WM_CLOSE, runner COMPLETED; pid 21384 lingered without a
window, TerminateProcess refused - noted honestly); disposable tree reset and
verified.
<!-- /re-report -->
