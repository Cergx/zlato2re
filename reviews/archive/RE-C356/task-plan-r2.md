<!-- re-plan {"cycle_id":"RE-C356","revision":2,"status":"active","type":"Connected placed debt progression","global_milestone":"G4","baseline_iteration":2246,"review_baseline":2247,"N":2,"latest_review":"reviews/review-RE-C356-r1.md"} -->

# RE-C356 r2 — Finish ordinary refusal/retry acceptance on the connected P551 debt route

## Outcome and accounting

Keep the original outcome: play the distinct `l10_1_4` D551 debt dialogue
from earned paid `l10_2` in the ordinary nonwalking placed terminal,
retaining the owner and payment. The r1 actual process joined the authored
arrival, speaker and played continuation. Refusal and retry were exercised
only at the travel method, not on the same ordinary paid route.

Cycle baseline 2246; review baseline 2247; preserve completed 2247 (1/10).
New interval 0/2: first 2248, review by 2249/before 2250, unchanged deadline.
After default applies the verified in-cycle receipt, recheck live workflow,
STOP and ownership and record `python tools/re_workflow.py begin --iteration 2248`
before substantive work. There is no closed-cycle reporting gate here.

## Required inputs and dependent work

1. Reuse the earned nonwalking schema5 input from
   `evidence/product-iteration-2245.json`: `l10_2:L10_2_e_L10_1`, Hero
   `532×1 + 812×995`, sole P543 recipient `MON_1_0_1=5`.
   `runs/iteration2245-c354/lifecycle/paid.json` SHA-256:
   `b7cdbce5dbf8194d5aeb2b0a15cc4a9f6fa103633dfda74281e21f9042f998e9`.
   If unavailable, regenerate by ordinary play at a new run path; no seeded
   owner. Close the real P543 offer without re-debit.
2. Reuse the r1 exact authored `tg_exit_L10_1_4.scr` handoff to
   `L10_1_4_e_L10_2` `(52,60,0)` and exact SEF/D551 placement/member guard.
   Exercise the real line handler with mismatched token, target and script
   case; use a token from a different source for a foreign-script control.
   Inject one failure at the SEF member read inside destination validation,
   after the exact edge and entry resolve. Arm only after startup and `exits`;
   don't substitute an unopened PAK or an earlier lookup failure. Reuse an
   existing observer/read wrapper at this boundary; no general fixture runner.
3. In the same held line session, immediately repeat the identical `travel`
   action after the refusal (passive readouts may sample state). Use real
   speaker discovery/admission and the D551 branch below. Separately use a
   supported walking startup in `l10_2` and issue the exact line `travel`
   command with no page open; the actual `walk_travel` boundary must refuse.
   Repair only an exposed defect in the existing finite route.

## Observable acceptance

- Retain the r1 actual nonwalking `python -m replay.placed_terminal
  --resume-checkpoint` observation: the earned P543 7741 no-pay close,
  emitted `exits` token, exact arrival and live `L10.P551_Debted_Woman`
  admission from `scripts\dialogs\l10_1\l10.p551_debted_woman.d551.age.cs`.
- At every targeted refusal, capture immediate pre/post source state, including
  level/target/entry/page and publication state, paid owner/recipient ledger,
  committed values, ordered requests and checkpoint path/bytes; for the walk
  control also observe the retained scene/Player and position. Each command's
  own output must contain its named refusal and no handoff/destination page.
  For the source fault, retain evidence of the reached SEF read, its restoration
  and exactly one handoff on the identical retry on the same receiver. Keep
  actual process scope explicit; a direct `travel_to` call is not acceptance.
- From that retry, consume the authored offers through 9734, reopen to 5175
  and play offered 8036. Compare the earned `L11_Turbern_Capital_n3_GetMoney=1.0`
  and ordered once-only `RS_QuestEnable(L10_money,hvarung)` /
  `RS_StageEnable(L10_money,L10_money_1)` pair with the retained paid owner,
  recipient and input bytes. Neither a zero-exit-code process nor an unrelated
  later happy path substitutes for this joined observation.

## Boundaries and review

PORT_ONLY, foreground-free. No native/captured, graphical, walkable-scene,
save-profile, P251 Diary, Vega/Konal, money transfer or commerce change.
Protect configured inputs; write only within project root, retain old run
artifacts and target verification to the affected commands, not the 222-test
modules again. C194/C355 verdicts unchanged. Review at N or only on the
documented early-review triggers; fix local query/harness issues in-cycle.
No user prerequisite;
`UA-C023-ATTACH` optional/deferred, `UA-OMO-VERSION` fulfilled.

Latest review: `reviews/review-RE-C356-r1.md`. Default verifies and applies
`reviews/transitions/RE-C356-r1-to-r2.json` with `verify-revision` and `revise`.
No new cycle, report reset or reporter.
