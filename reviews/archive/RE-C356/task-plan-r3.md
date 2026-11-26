<!-- re-plan {"cycle_id":"RE-C356","revision":3,"status":"active","type":"Connected placed debt progression","global_milestone":"G4","baseline_iteration":2246,"review_baseline":2248,"N":1,"latest_review":"reviews/review-RE-C356-r2.md"} -->

# RE-C356 r3 — Reach the post-entry validation refusal and play the identical retry

## Outcome and accounting

Finish the same finite outcome: the earned paid `l10_2` terminal reaches
and plays D551 in `l10_1_4` without losing or re-debiting the paid owner.
R1 validates actual startup and connected success. R2 validates ordinary
wrong-edge and walking refusals and a same-receiver SEF read retry, but
failed the **entry-resolution** read, not the new **post-entry D551
validation** read. Reuse those supported observations; exercise only the
missing post-entry refusal through the played retry.

Cycle baseline 2246; review baseline 2248; preserve completed starts and
reports 2247–2248 (2/10). Interval 0/1: next and review by 2249, unchanged
deadline. After default applies the verified revision, recheck live
workflow, STOP and ownership; record
`python tools/re_workflow.py begin --iteration 2249` before substantive
work. No closed-cycle reporting gate.

## Required inputs and dependent work

1. Reuse the earned schema5 nonwalking producer from
   `evidence/product-iteration-2245.json`: `l10_2:L10_2_e_L10_1`, Hero
   `532×1 + 812×995`, sole P543 recipient `MON_1_0_1=5`.
   `runs/iteration2245-c354/lifecycle/paid.json` SHA-256
   `b7cdbce5dbf8194d5aeb2b0a15cc4a9f6fa103633dfda74281e21f9042f998e9`.
   If absent, regenerate via ordinary play at a new path; never seed the
   owner. Close real P543 7741 via offered 7289 without re-debit, then
   use the live `exits` token.
2. Reuse the existing held line-loop harness into a new run path. On the
   exact `travel l10_1_4 tg_exit_L10_1_4.scr`, let the real outgoing-graph
   scan and named entry read finish. Scope a one-shot `OSError` on
   `levels\single\l10_1_4\l10_1_4.sef` to the real
   `_validate_sef_only_travel` call after exact entry resolution. Observe
   the passed edge, entry `(52,60,0)` and requested member; delegate to the
   real validator, do not make the validator itself throw. Restore the
   original read binding before retry. An ordinal alone does not prove
   which stage failed, and the previous `travel source read failed` is
   not the required diagnostic.
3. Retry the identical line on the same paid receiver and play D551 from
   the resulting destination. No restart, detached speaker launch or
   direct `travel_to` proof. Label ordinary handler versus production
   startup accurately. Repair only an exposed defect on this route.

## Observable acceptance

- In the refused command's own output, require `Refused: SEF destination
  source refused: <injected message>` and no handoff or destination page.
  Capture immediate pre/post receiver snapshots before any readout or
  retry, with values copied rather than mutable aliases: level/target/entry,
  page/publication, paid owner/recipient, committed values, ordered
  requests and adopted path/input bytes or digest. Record restoration of
  the original read binding and prove the retry publishes exactly one
  `L10_1_4_e_L10_2` handoff.
- On that receiver use emitted `speakers`/`speaker`, with D551 at `(29,40)`
  from `scripts\dialogs\l10_1\l10.p551_debted_woman.d551.age.cs`. Play
  16931 → 3255 → 9731 → 9733, then 9734, reopen 5175 and take offered 8036.
  Confirm only `L11_Turbern_Capital_n3_GetMoney=1.0` was added, exact
  ordered once-only `RS_QuestEnable(L10_money,hvarung)` /
  `RS_StageEnable(L10_money,L10_money_1)`, and unchanged paid owner, sole
  recipient and original checkpoint bytes.
- Retain r1 production startup, r2 command-bounded wrong-edge refusals,
  actual walk refusal with `(318,2497)` and no handoff, and the continued
  222-test regression. Do not relabel r2's early entry failure or rerun the
  broad checks unless a changed contract requires it.

## Boundaries and review

PORT_ONLY, foreground-free. No native/captured/graphical or walking D551
scene, generalized SEF travel, Save/profile change, installed Diary, debt
settlement, P251, Vega/Konal or commerce. Preserve protected inputs and
immutable prior artifacts; C194/C355 unchanged. Review after 2249; if
the scoped path still fails, name the missing stage and report partial
without weakening acceptance. No user prerequisite; `UA-C023-ATTACH`
optional/deferred, `UA-OMO-VERSION` fulfilled.

Latest review: `reviews/review-RE-C356-r2.md`. Default applies
`reviews/transitions/RE-C356-r2-to-r3.json` via `verify-revision` and
`revise`. No activation, report reset or reporter.
