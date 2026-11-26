<!-- re-plan {"cycle_id":"RE-C357","revision":1,"status":"active","type":"Connected placed debtor response","global_milestone":"G4","baseline_iteration":2249,"review_baseline":2249,"N":3,"latest_review":"reviews/review-RE-C356.md"} -->

# RE-C357 r1 — Play the debtor's response to the earned D551 assignment

## Outcome and accounting

In the ordinary nonwalking placed terminal, follow Grimhild's authored
request to speak to Ketil and play the first distinct authored debtor
response enabled by taking that assignment. Keep the paid P543 state on
the same receiver through the D551 close, authored return and debtor
reply. A return ending at the already-supported generic P552 page 1620 /
reply 3285 alone is a control, not the new outcome.

Cycle/review baseline 2249; interval 0/3, cycle 0/10. First 2250, review by
2252/before 2253. After transition and verified C356 reporting, recheck
workflow, STOP and ownership and durably record
`python tools/re_workflow.py begin --iteration 2250` before substantive work.

## Required inputs and dependent work

1. Reuse the earned nonwalking paid schema5 producer
   (`evidence/product-iteration-2245.json`): `l10_2:L10_2_e_L10_1`,
   Hero `532×1 + 812×995`, sole P543 recipient `MON_1_0_1=5`.
   `runs/iteration2245-c354/lifecycle/paid.json` SHA-256
   `b7cdbce5dbf8194d5aeb2b0a15cc4a9f6fa103633dfda74281e21f9042f998e9`.
   If unavailable, regenerate through ordinary payment at a new path,
   not by seeding an owner. Reuse C356's P543 7741/7289 no-redebit close
   and emitted `tg_exit_L10_1_4.scr` handoff; D551 9733 names Ketil, and
   offered 9734 earns the actual scalar and ordered request pair. Do not
   redo C356's validation-fault run.
2. Bind the documented reverse `tg_exit_L10_2.scr` to the live
   `l10_1_4` edge and named `L10_2_e_L10_1_4` entry; pin the exact
   single-player script and entry. Bind the named debtor to the actual
   placement and dialogue member. Prior C194/C226 `L10.P552_Debtor` at
   `(247,129)` with page 1620 and 3285 is a positive baseline, not proof
   of the identity or of a D551-dependent offer. Resolve the exact
   authored reader, offer and reply effect from that member and the
   state its branch actually consumes. Do not assume that the reader
   uses the D551 scalar alone or infer a money effect from dialogue text.
3. Use one production paid line session for the full earned branch and a
   matched nonaccepted control from the same input through the same
   arrival and speaker, without earning 9734. Follow any concrete
   required writer the reader actually needs if reachable with bounded
   supported play. Fix only an observed evaluator/admission/delivery
   gap using the existing source-backed handlers; no product change if
   connected distinct play already works. If source contradicts the
   lead or a necessary input cannot be reached, retain the baseline
   positive and identify the first exact gap; do not substitute generic
   3285, a free-standing debtor launch or a speculative implementation.

## Observable acceptance

- Use actual `exits` and `speakers` output on the held earned receiver.
  Observe the resolved return, exact debtor identity/member and a
  page/offer difference tied to the authored reader against the matched
  nonaccepted arm. Record the earned scalar and exact ordered diagnostic
  pair on the return, not a fabricated Diary or manually installed flag.
- Take an emitted reply on the distinct branch and observe its authored
  next page, close or effect. Compare paid owner, sole P543 recipient,
  paid input bytes and carried progression at arrival and after play;
  assert only source-bound additional deltas. No debt reward or
  currency transfer unless its exact authored writer and resulting
  owner delta are both bound and observed. If a necessary effect is
  unbound, the complete continuation remains partial.
- If a changed path adds fallible preparation, check one reached named
  refusal with no new publication and the identical retry through the new
  playable branch. Otherwise retain C356's existing refusal evidence.
  Run only changed-path consumer checks; no broad revalidation cycle.

## Boundaries and review

PORT_ONLY, foreground-free. No generic settlement or trade, installed
Diary, Save/profile expansion, walking/graphical D551, native/captured
parity, P251 or Vega/Konal. Preserve C194/C226/C355/C356 and protected
inputs. Review at N or the documented early-review triggers; local
source/harness repairs remain in plan. No user prerequisite;
`UA-C023-ATTACH` optional/deferred, `UA-OMO-VERSION` fulfilled.

Latest review: `reviews/review-RE-C356.md`. Verify and activate
`reviews/transitions/RE-C356-to-RE-C357.json`, then verify and acknowledge
the one C356 closed-cycle reporter before 2250.
