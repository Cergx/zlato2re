<!-- re-plan {"cycle_id":"RE-C359","revision":1,"status":"active","type":"Earned Ketil repayment Save/Load","global_milestone":"G5","baseline_iteration":2251,"review_baseline":2251,"N":3,"latest_review":"reviews/review-RE-C358.md"} -->

# RE-C359 r1 — Save and resume Ketil's earned repayment

## Outcome and accounting

Make the ordinary nonwalking placed terminal save a closed repaid P552
visit and restore it through both held `load` and independent
`--resume-checkpoint`. The player can continue with the live, packaged
Ketil offer after restore, without losing the 500 coins, assignment or
carried requests or rerunning the grant during restore. This is new
persisted play, not a report-back, Diary or existing-save proof cycle.

Cycle/review baseline 2251; interval 0/3, cycle 0/10. First 2252,
review by 2254/before 2255. After verified activation and C358 reporting,
recheck workflow, STOP and ownership and durably record
`python tools/re_workflow.py begin --iteration 2252` before substantive work.

## Required inputs and dependent work

1. Use the ordinary paid producer from C354 and the exact C356/C357
   route (`evidence/product-iteration-2245.json`, `-2249.json`, `-2250.json`,
   and C358's `product-iteration-2251.json`; resolve the full paths under
   `evidence/`). If the C354 paid file is absent, earn it in a check-local
   output path, not by supplying seeded state. Play D551 9734, return by
   the emitted `travel L10_2 tg_exit_L10_2.scr` to `L10_2_e_L10_1_4`
   `(44,154,5)`, select the actual `L10.P552_Debtor` at `(247,129)`,
   take the emitted 8058/8062/8065/8068/2129 choices and close. This
   state must come from play; the paid schema5 file is an input, not
   the repaid fixture. Observe the ordinary current Save refusal and
   bind the actual repaid reopen/next offer before shaping the codec.
2. Follow `PlacedSession._checkpoint_profile`, `save`, journey source
   reconstruction and both Load/startup dispatch paths. Schema5
   cannot carry the ordered requests; schema9 P551 cannot carry the
   paid owner, ledger and return entry. Reuse existing strict bounded
   codec, source binding and atomic write/install; do not widen
   either old format or add a parallel persistence framework. Admit
   only the source-bound closed nonwalking repaid visit; use the same
   domain for writer and readers. Expose any changed reader through
   the real CLI, not a direct decoder call standing in for play.
3. Write a new file in the ordinary loop. Restore that same file in a
   held receiver with a deliberately different earned live state
   (the accepted/no-collection Kredit2 branch is a suitable control)
   and from an independent CLI startup. Play the actual offered
   continuation on restore against the uninterrupted repaid replay.
   Do not hardcode a non-repeat policy if the authored branch differs.

## Observable acceptance

- A real post-2129 `save` writes the exact entry/speaker identity,
  closed scalar population (`L11_Turbern_Capital_n3_GetMoney=1.0`,
  `L11_Kredit_man_povtor=3.0`), Hero 812×1495 and 532×1, exact paid
  P543 recipient `MON_1_0_1=5`, and ordered
  `RS_QuestEnable(L10_money,hvarung)` then
  `RS_StageEnable(L10_money,L10_money_1)` once. No synthetic quest,
  owner, diary or transient page state in the file.
- The ordinary held and fresh readers reconstruct the same package
  sources and entry, restore those fields and actually publish/play
  the source-backed P552 continuation. Distinguish passive restore
  from startup auto-open and from any later selected reply. Neither
  restore reapplies the grant; prove with the immediate owner/result
  observations and unchanged paid and saved input bytes. Observe any
  later grant only if the original authored offer actually permits it.
- A Save while an offer is open writes no replacement. One reached
  bad-entry or wrong-request Load refuses without adopting the path,
  changing the active receiver or modifying bytes; a valid Load on
  that receiver works. Reuse current input/atomic-save coverage where
  applicable and verify the actual changed path with focused checks.
  No permanent regression requires an ignored prior run.

## Boundaries and review

PORT_ONLY and foreground-free. One closed repaid P552 return checkpoint;
no other debt branches, wider SEF admission, walking/Tk or native/captured
parity, report-back/delivery, installed Diary/quest VM, commerce, P251 or
Vega/Konal. C354 schema5, prior P551 schema9 and spatial profiles stay
compatible. Follow a concrete source/caller dependency within the plan;
review at N, achieved scope or documented material invalidation. No
user prerequisite; UA-C023-ATTACH optional, UA-OMO-VERSION fulfilled.

Latest review: `reviews/review-RE-C358.md`. Verify and activate
`reviews/transitions/RE-C358-to-RE-C359.json`, then verify and acknowledge
the one C358 reporter before 2252.
