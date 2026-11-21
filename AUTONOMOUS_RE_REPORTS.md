<!-- re-reports {"cycle_id":"RE-C347","revision":1,"review_baseline":2227,"N":4} -->

# Active autonomous RE iteration reports

RE-C347 r1/G4/N4 — Advance the King's amulet bargain past the rejection.
Cycle and review baseline 2227; first 2228; review by 2231.
The closed C346 reports are archived verbatim in `reviews/archive/RE-C346/iteration-reports.md`.

<!-- re-start {"iteration": 2228, "iteration_id": "Iteration2228", "cycle_id": "RE-C347", "started_utc": "2026-11-21T12:38:42.673736+00:00"} -->

<!-- re-report {"iteration": 2228, "iteration_id": "Iteration2228", "cycle_id": "RE-C347", "outcome": "partial", "body_sha256": "6768d33c9355671e9e72ced14eb3afe4daf75ea3171aeefc11d13e548a3ce417"} -->
RE-C347 r1 iteration2228 PARTIAL (PORT_ONLY). Ordinary paid2 CLI took offered13510 choice13508; page13509 offered only12782, which closed with L11_Turbern_King_povtor=1.0 and reopened13503. This is the no-advance rejection control, not the amulet advancement. Source binding found the first distinct gate at Konal P569: l14_1 placement55,154 member scripts\dialogs\scen1\l14.p569_invisible_mage.d569.age.cs; page16099 offers only[16101,777] by default and adds reply16110 when L06_MarvCapital_s1_GetAmulet=41. Selecting16110 emits page634, writes L06=42.0, records StageComplete(never,never_8)/StageEnable(never,never_9), closes, and reopens page9947 asking for hydra iron and the King's nail clippings. The same script contains the later QST_1_0_123/QST_1_0_96 transfer and L06=43 branch, not reached. However no ordinary transition into l14_1 was bound: from paid2/l10_2_1 the packaged loadarea exits are only L21_2/L10_2 and there is no globalmap exit; CLI travel l14_1 tg_exit_GM.scr refused (walk mode supports ... not l14_1). The Konal probe therefore used only L06/L11 overrides and does not claim paid owner consumption. During the ordinary repeat owner812x995+532x1, P543 MON5, L06=41 and the two ordered requests remained; only L11 changed; paid2 bytes matched. Tests: palace8 OK27.225s; final101 OK68.383s. Artifacts c347-repeat SHA0181cc65, CLI SHA74ce2a08, Konal gate SHAb1d055ec, source-bind SHAaeac0c95; evidence/product-iteration-2228.json; validator failures0. No product code changed. Limits: no l14_1 entry/global-map selection, reagent producers unbound, no item transfer/amulet/quest/native/graphical claim; optimization UNMEASURED.
<!-- /re-report -->
