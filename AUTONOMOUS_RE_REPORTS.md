<!-- re-reports {"cycle_id":"RE-C340","revision":1,"review_baseline":2220,"N":4} -->

# Active autonomous RE iteration reports

RE-C340 r1/G5/N4 — Keep the P543 payment after returning to the Commander.
Cycle and review baseline 2220; first 2221; review by 2224.
The closed C339 reports are archived verbatim in `reviews/archive/RE-C339/iteration-reports.md`.

<!-- re-start {"iteration": 2221, "iteration_id": "Iteration2221", "cycle_id": "RE-C340", "started_utc": "2026-11-20T23:34:27.980007+00:00"} -->

<!-- re-report {"iteration": 2221, "iteration_id": "Iteration2221", "cycle_id": "RE-C340", "outcome": "completed", "body_sha256": "763a3c7668c8d27da60aa6252c38ff3402d8753b2e55f81b62c3cb81878977c8"} -->
## RE-C340 r1 / iteration 2221 — paid P543 return and Load

Goal: carry a real P543 payment back to the Commander, persist both owner and recipient ledger, and restore or clear them from held Loads without replaying the debit.

Implementation: one returned-Commander state predicate now drives encode, decode and the live writer. The old unpaid domain remains (812×1000 + 532×1, isolated Colonel1/2, empty ledger). The added paid domain is exact: 812×995 + 532×1, Colonel1+P551 committed map, sole `L10.P543_Anarchists_Agent / MON_1_0_1=5`, reusing `_paid_l10_pair`. The reader assigns the decoded ledger, including empty, before publication; held and startup dispatch pass the selected payload so decode does not reread.

Observed: C339 schema22 took `tg_exit_L10_2.scr` to `L10_2_e_L10_1`; Go P543 opened page7741 with 7742/7289, 7742 opened receipt7750, Dismiss left 812×995+532×1 and the sole ledger. Exact return gave `L10_1_e_L10_2` at2598,1078; Commander page7644 offered7645/7646; Dismiss preserved the paid pair. Ordinary Save wrote 1892B schema16 SHA `5da0cc61…` with entry, origin start2400,1125, XY2598,1078, paid owner/ledger and L12=1/L13=1.

Same panel one-read Load of pinned C272 `returned-a.json` installed 812×1000+532×1, empty ledger, committed L12=1 only and XY2598,1078. A valid paid copy changing only MON amount to4 refused at the named payment guard with unpaid display/XY/progress/no page, installed photo/markers and bytes unchanged. One-read Load of the new paid document restored 812×995+532×1, the ledger, both committed values, entry and XY. Open page7644 offered7645/7646; 7645 closed nonreward, retained the pair and wrote L12=2 with no item/request change.

Artifact: `runs/c255-acq-20261120T234052Z-18952-483200/c340-shots/c340-paid.json` SHA `8635503f…`; document SHA `5da0cc61…`. Tests: C340 OK32.923s; C339+C338 OK14.977s.

Verification note: the older `test_zzzzzzzz_commander_progression` failed after 46.9s at a stale status wording assertion (`x=2400 y=1125` vs current `Journey restarted at 2400,1125`); no returned-state assertion failed, and C340 directly exercised the unchanged unpaid document.

Limits: PORT_ONLY generated/invoked Tk, same-process GUI only, full desktop foreground/pump envelope partial, no native commerce/world-save claim, paid admission binds the single observed map/ledger; optimization UNMEASURED.
<!-- /re-report -->
