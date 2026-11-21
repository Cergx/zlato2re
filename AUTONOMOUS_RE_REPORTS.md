<!-- re-reports {"cycle_id":"RE-C342","revision":1,"review_baseline":2222,"N":4} -->

# Active autonomous RE iteration reports

RE-C342 r1/G5/N4 — Save and resume the paid cave-side Commander return.
Cycle and review baseline 2222; first 2223; review by 2226.
The closed C341 reports are archived verbatim in `reviews/archive/RE-C341/iteration-reports.md`.

<!-- re-start {"iteration": 2223, "iteration_id": "Iteration2223", "cycle_id": "RE-C342", "started_utc": "2026-11-21T00:05:48.992246+00:00"} -->

<!-- re-report {"iteration": 2223, "iteration_id": "Iteration2223", "cycle_id": "RE-C342", "outcome": "completed", "body_sha256": "6902ba437541285cef3ec04f4f676f07bf178898bd939794d05f72cdf323814e"} -->
## RE-C342 r1 / iteration 2223 — paid cave-side Commander phases

Goal: make the reached paid Commander visit at `L10_1_e_L10_5` durable before and after offered 7651, restore either phase and play the matching continuation without another payment or item reward.

Implementation: one schema22 state predicate now drives encoder, decoder, live writer and both installers. Unpaid Colonel1/2+P5511 cases remain 812×1000+532×1 with empty ledger. Paid Colonel1/2+P5511 phases admit exactly 812×995+532×1 and sole `L10.P543_Anarchists_Agent/MON_1_0_1=5`, reusing `_paid_l10_pair`. Paid documents additionally pin the packaged P543 payer and Commander reader members resolved through `placed_person_entry`; unpaid pins remain valid. Both installers replace the decoded ledger, including empty; one selected payload per action. Schemas16/18/20/21 and travel edges are untouched.

Pre-change control: detached worktree at pre-C342 HEAD `e953ffacd` (plus the current uncommitted `cs_dialogue.py`/`host_paths.py` needed to run) reached the paid return at174,1282 with L12=2, paid pair and sole ledger; actual Save refused `requires exactly one 532x1 and one 812x1000 row` without a file. Log SHA `454ba6e7…`; worktree removed.

Observed: from C341 paid cave, live `tg_exit_L10_5.scr` and `tg_exit_L10_1.scr` returned to `L10_1_e_L10_5`. Go Commander opened actual page7649 with 7650/7651; Dismiss and ordinary Save wrote 3010B schema22 SHA `81e689c3…` with paid owner/ledger, L12=2/L13=1, entry, origin start2400,1125 and XY2454,1186. The already playable 7651 closed with no item/request, set L12=1, and ordinary Save wrote 3010B SHA `03de36ba…` with the paid pair/ledger.

Same panel one-read Load of C339 unpaid scalar1 installed 812×1000+532×1, empty ledger, L12=1/L13=1 at2454,1186. A valid paid2 copy changing only MON amount to4 refused at the paid-recipient guard, preserving unpaid live state/XY/no page, exit selector, photo, markers and bytes. One-read paid2 Load restored L12=2 and page7649/7651 closed to L12=1; one-read paid1 Load restored L12=1 and page7644/7645 closed to L12=2, with no item commands or quest requests.

The other changed installer was exercised by `tests/schema22_paid_resume_reader.py`: real `PlacedSession.resume` on paid2 installed the paid owner/ledger/entry, then `walk_go`/`walk_open` reached page7649/7650/7651 and 7651 left L12=1 with the paid pair and no item commands.

Artifact: `runs/c255-acq-20261121T000948Z-13404-338000/c342-shots/c342-paid-return.json` SHA `be1be255…`; paid2 SHA `81e689c3…`; paid1 SHA `03de36ba…`. Tests: C342 OK24.712s; C337+C339+C341 regression OK54.734s.

Limits: PORT_ONLY generated/invoked Tk, same-process GUI only, full desktop foreground/pump envelope partial, no native/captured availability/world save/generic debt claim; paid phase admission binds the two observed maps and one ledger; pre-change refusal is a background worktree prefix control; optimization UNMEASURED.
<!-- /re-report -->
