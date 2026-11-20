<!-- re-plan {"cycle_id":"RE-C340","revision":1,"status":"active","type":"Payment return integration and persistence","global_milestone":"G5","baseline_iteration":2220,"review_baseline":2220,"N":4,"latest_review":"reviews/review-RE-C339.md"} -->

# RE-C340 r1 — Keep the P543 payment after returning to the Commander

## Outcome and accounting

Continue the earned cave-side Commander Journey through the existing packaged
`l10_1↔l10_2` route. Make one real P543 payment, return to the Commander and save
the stopped, closed state. Held Load must restore or clear the exact payment
effect according to the document, without changing the authored Commander/P551
progress or replaying the debit. Baseline/review baseline 2220, N4, first
2221, review by 2224 before any 2225 start; hard maximum 10 unique starts.
Begin durably before substantive work; count failures and interruptions.

## Dependent work

1. Reuse C339's earned Colonel1/P5511 schema22:
   `runs/c255-acq-20261120T232513Z-15396-811200/c339-shots/c339-scalar1.journey`
   (`a34e7f5e80115a732e3a1dda3c73c86f748baf48cd671276449740c149810407`).
   Bind `tg_exit_L10_2.scr` → `L10_2_e_L10_1` and the reverse
   `tg_exit_L10_1.scr` → `L10_1_e_L10_2` to the live packaged controls.
   Reuse C281/C323's P543 payment lead (7741→7750); verify the actual offer,
   debit, closed boundary and reverse travel with both committed values.
   Pin an existing earned unpaid returned-Commander document (C272 or its
   supported route) as a distinct positive; no seeded positive state.
2. `walk_save_returned_commander_position` and the returned-Commander
   decoder currently accept only the unpaid owner/empty ledger and an
   isolated Colonel scalar. Its installer does not assign `script_owners`
   from the decoded document and can retain a previously paid recipient on
   an unpaid Load at the same entry. Establish the live baseline and bind
   writer, validation and installation to the exercised data. The existing
   returned-Commander document already has a ledger field. Keep its old
   unpaid domain and add only the source-observed paid return with exact
   committed map, `532×1` and `812×995` once each, and
   `L10.P543_Anarchists_Agent / MON_1_0_1=5` as the sole ledger entry.
   Reuse exact payment-pair validation and the atomic writer. Preserve exact
   route, footprint, original `RL_5` origin and resource/evaluation checks;
   pin the required payment sources. Dispatch and decode from the same
   payload. Restore both owner and ledger, including an empty unpaid
   ledger, before publishing controls. No new schema or widened payment,
   cave-side, unrelated route, or `l10_2` paid-profile admission.
3. Verify through the ordinary held Journey. For any desktop path gate
   STOP and operator-away/idle before root/child creation; bind target
   HWND/PID, foreground and focus before action and every pump, abort on
   user activity and use target-window capture as needed. Do not use the
   C338/C339 lift/focus/pump-then-check helper. If the gate refuses, continue
   background-safe source/model work and report UI acceptance unverified.

## Intended consumer acceptance

- Open C339's earned save, take the live `l10_2` exit, Go/Open the actual
  P543 row and invoke the offered payment. Show `812×1000 → 812×995`,
  `532×1` unchanged and the exact recipient `5`, with no duplicate transfer.
  Close and take the exact packaged return. Observe the actual Commander
  controls, carried progress and payment pair. Save the reached closed
  `L10_1_e_L10_2` state via the ordinary Save control to a new path; record
  entry, distinct original origin, exact walker XY and content.
- In the same returned panel, Load the earned unpaid checkpoint, showing
  `812×1000` with no recipient or P551 state from the paid receiver. Then
  Load the paid checkpoint, showing the restored `812×995`, recipient `5`,
  P551/Commander map, entry and XY. Join reader-return payloads to the
  pinned documents and compare their byte preservation. Open the actual
  restored Commander page and invoke an offered nonreward reply, retaining
  the pair with no additional debit, grant or request. A helper/codec pass
  or unchanged pre-Load progress is not consumer acceptance.
- Between unpaid and paid Load, use one valid-shape copy of the paid
  document that changes only the P543 amount. Require the named payment
  guard (not broken JSON or a different profile), unchanged presented
  frame/selection and inspected live progress, owner and ledger, unchanged
  files, then successful Load of the original earned paid document in
  that same panel.

## Limits and review

- PORT_ONLY exact two-way route and returned payment pair; no native/captured
  admission, generic commerce, debt-quest completion or world-save claim.
  Preserve the old unpaid return and C339 cave-side behaviors.
- Review at N or early only on achieved outcome, material invalidation,
  necessary protected-file change or repeated equivalent failure without a
  useful in-plan alternative. Keep source binding, implementation and
  consumer acceptance in one cycle. No proof-only finalizer.
- No user prerequisite; `UA-C023-ATTACH` optional/deferred,
  `UA-OMO-VERSION` fulfilled. STOP, mode, owner and routing unchanged.

Latest review: `reviews/review-RE-C339.md`. Verify specialist execution and
`reviews/transitions/RE-C339-to-RE-C340.json`, align factual STATE and
activate; await one verified C339 closed-cycle reporter before 2221.
