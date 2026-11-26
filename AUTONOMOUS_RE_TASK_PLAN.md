<!-- re-plan {"cycle_id":"RE-C358","revision":1,"status":"active","type":"Connected placed debt report-back","global_milestone":"G4","baseline_iteration":2250,"review_baseline":2250,"N":3,"latest_review":"reviews/review-RE-C357.md"} -->

# RE-C358 r1 — Report back to Grimhild after Ketil pays

## Outcome and accounting

Complete the source-supported creditor-side continuation in the ordinary
nonwalking placed terminal. Bring the live result of Ketil's repayment
back to Grimhild and play her authored response or delivery to its
observable outcome. C357's paid debtor close is the input, not the
success criterion. Do not presume there is a currency debit, quest
completion or any particular reply.

Cycle/review baseline 2250; interval 0/3, cycle 0/10. First 2251, review
by 2253/before 2254. After verified activation and C357 reporting,
recheck workflow, STOP and ownership and durably record
`python tools/re_workflow.py begin --iteration 2251` before substantive work.

## Required inputs and dependent work

1. Reuse C354's paid schema5 input (`evidence/product-iteration-2245.json`),
   `runs/iteration2245-c354/lifecycle/paid.json`, SHA-256
   `b7cdbce5dbf8194d5aeb2b0a15cc4a9f6fa103633dfda74281e21f9042f998e9`.
   If absent, reproduce it by ordinary payment to a new path, not by
   seeding Hero state. Use `python -m replay.placed_terminal --resume-checkpoint <paid>`
   and the retained C356/C357 command route to earn 9734, cross the
   exact reverse edge to Ketil and close his grant path at 2129. At
   departure expect 812×1495, 532×1, sole P543 recipient 5, the earned
   assignment scalar, `L11_Kredit_man_povtor=3.0` and the original
   ordered `L10_money` pair. Keep the same receiver through the return.
2. Reuse the exact `travel L10_1_4 tg_exit_L10_1_4.scr` edge from
   live `exits` to `L10_1_4_e_L10_2` `(52,60,0)` and the `speakers`
   binding for `L10.P551_Debted_Woman` at `(29,40)`. Pin the packaged
   D551 member and the report-back predicate, offered branch and
   downstream writers actually reached. Distinguish assignment,
   debtor close state, live owner and carried requests; prove which
   inputs the authored reader needs rather than inferring from text.
   Follow a concrete missing producer if reachable on this route.
3. Run a matched accepted-assignment/no-collection control from the
   same paid input and through the same travel and speaker sequence.
   Ketil's offered 8060 on 8057 is the lead; verify its close leaves
   the assignment and ordered pair but does not pay. Observe both
   D551 continuations. The accepted pre-collection 5175/8036 is
   already supported; merely reaching it again is not success.
   If actual play exposes an evaluator/effect-delivery gap, implement
   only the source-bound contract and verify the original failing
   action through the ordinary consumer. No product change if it works.

## Observable acceptance

- On the collection receiver, take the exact emitted edge, select
  the actual D551 row, and consume her packaged report-back
  offer in the port. Show the source-backed difference from the
  assignment-accepted control and the resulting page, close or
  authored reopen. Record the actual deciding values at arrival.
- Compare live Hero, script-owner ledger, committed values and ordered
  requests before and after the selected action and in the control.
  Paid input bytes, sword and unrelated P543 ledger must survive.
  Assert only authored deltas, including exact item, amount and owner
  if delivery moves money. A quest request is not an installed Diary
  or native completion. Check repeat behavior if the authored branch
  specifies it; do not invent a duplicate-payment rule.
- When a changed path introduces fallible preparation, exercise one
  reached refusal with no partial publication/effect and retry the
  identical offered action on that receiver. Otherwise reuse C356's
  arrival refusal coverage. Keep checks local to the changed behavior.
  A permanent regression must not require a git-ignored retained run.

## Boundaries and review

PORT_ONLY, foreground-free. No general settlement/commerce, quest
VM/Diary expansion, Save/profile change, walking/graphical D551,
native/captured parity, P251 or Vega/Konal. If the intended branch
cannot be played, retain the exact first unbound producer, reader or
admission dependency and close only at the supported scope; do not
install flags or owners or substitute detached dialogue. Review at N
or a documented early-review trigger; repair local source/harness
issues within plan. No user prerequisite; UA-C023-ATTACH optional,
UA-OMO-VERSION fulfilled.

Latest review: `reviews/review-RE-C357.md`. Verify and activate
`reviews/transitions/RE-C357-to-RE-C358.json`, then verify and acknowledge
the one C357 closed-cycle reporter before 2251.
