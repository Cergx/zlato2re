<!-- re-reports {"cycle_id":"RE-C341","revision":1,"review_baseline":2221,"N":4} -->

# Active autonomous RE iteration reports

RE-C341 r1/G5/N4 — Resume the cave after the paid Commander continuation.
Cycle and review baseline 2221; first 2222; review by 2225.
The closed C340 reports are archived verbatim in `reviews/archive/RE-C340/iteration-reports.md`.

<!-- re-start {"iteration": 2222, "iteration_id": "Iteration2222", "cycle_id": "RE-C341", "started_utc": "2026-11-20T23:50:50.884007+00:00"} -->

<!-- re-report {"iteration": 2222, "iteration_id": "Iteration2222", "cycle_id": "RE-C341", "outcome": "completed", "body_sha256": "6cdc260deadf98b1a19e4bf314a9340dded9eb44040a13aa8af25a2ead33cd79"} -->
## RE-C341 r1 / iteration 2222 — paid cave continuation and persistence

Goal: carry the paid post-7645 state through `l10_5` into `l21_2`, save the stopped cave position, Load paid/unpaid contrast and play the authored return without replaying payment.

Implementation: one schema21 state predicate now drives encode, decode, the live writer and both installers. The unpaid domain remains Colonel1+P5511 with 812×1000+532×1 and empty ledger. The observed paid domain is Colonel2+P5511, exactly 812×995+532×1 and sole `L10.P543_Anarchists_Agent/MON_1_0_1=5`, reusing `_paid_l10_pair`. The decoded ledger, including empty, is threaded through `placed_terminal` and `placed_session`; schemas16/18/20/22 and travel edges are untouched.

Pre-change control: a detached worktree at pre-C341 HEAD `b39f15f57` (with the current uncommitted `cs_dialogue.py` needed to import) reached the paid cave `L21_2_e_L10_5` at1194,3046 and actual `walk_save_l21_2_position` refused `the l21_2 save requires both earned scalars` without creating a file. Log SHA `168e4424…`; worktree removed after the probe.

Observed: C340 paid schema16 opened actual page7644/7645, retained 812×995+532×1 and the sole ledger, then live `tg_exit_L10_5.scr` and `tg_exit_L21_2.scr` reached the cave entry. Four right steps reached1194,3046 with no repeat payment. Ordinary Save wrote 2728B schema21 SHA `5e085646…` with paid owner/ledger, L12=2/L13=1, entry, origin start2400,1125 and XY1194,3046.

From `L10_5_e_L21_2`, one-read Load of pinned C335 installed unpaid XY1182,3046, 812×1000+532×1, empty ledger and L12=1/L13=1. A valid paid cave copy changing only MON amount to4 refused at `paid recipient is not MON_1_0_1=5` with live state/XY, exit selector, photo, markers/marker level and bytes unchanged. One-read Load of the paid cave restored 812×995+532×1, sole ledger and L12=2/L13=1 at1194,3046. Actual rows returned through `L10_5_e_L21_2` and `L10_1_e_L10_5`; Commander Go produced page7649 with 7650/7651, and 7651 closed with the paid pair intact, L12=1/L13=1, no item commands and no quest requests.

Artifact: `runs/c255-acq-20261120T235510Z-16856-830100/c341-shots/c341-paid-cave.json` SHA `222f121d…`; document SHA `5e085646…`. Tests: C341 OK25.405s; C335+C340 regression OK50.214s.

Limits: PORT_ONLY generated/invoked Tk, same-process GUI only, full desktop foreground/pump envelope partial, no native payment/world-save/generic debt claim, paid cave admission binds the single observed map/ledger; pre-change refusal is a background worktree prefix control, not a GUI screenshot; optimization UNMEASURED.
<!-- /re-report -->
