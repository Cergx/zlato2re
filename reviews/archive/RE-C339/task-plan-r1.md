<!-- re-plan {"cycle_id":"RE-C339","revision":1,"status":"active","type":"Authored Journey continuation persistence","global_milestone":"G5","baseline_iteration":2219,"review_baseline":2219,"N":4,"latest_review":"reviews/review-RE-C338.md"} -->

# RE-C339 r1 — Save the authored post-reply Commander state

## Outcome and accounting

After the player chooses the actual cave-side Commander repeat reply 7651,
ordinary Save must preserve the resulting stopped, closed state. Ordinary
Load must restore that exact state from a different Commander scalar, and the
player must be able to continue the authored conversation without replaying
the reward or losing the prior P551 state. Baseline/review baseline 2219,
N4, first 2220, review by 2223 before any 2224 start; hard maximum 10 unique
starts. Begin durably before substantive work; count failures/interruption.

## Dependent work

1. Pin C337's earned schema22 input, not a hand-authored positive:
   `runs/c255-acq-20261120T225607Z-11136-324700/c337-shots/c337-commander.journey`
   (`54fb63f8ff7415904f27e02e74df52808a64c4d912bd83b8ebba382d206577d9`).
   Reuse C338's retained page7649/reply7651 result and bind the live
   producer to the writer and both reader sides. `journey_save` dispatch,
   `walk_save_cave_returned_commander_position` and the schema22 codec
   currently require Colonel2/P5511. That source veto is not an observed UI
   refusal. Confirm the outgoing authored continuation from restored
   Colonel1/P5511; use the C337 7644/7645 path as the positive lead, not a
   fabricated reply, automatic re-open or assumption about the actual offer.
2. Admit exactly the two sourced closed cave-side maps (Colonel1 or 2,
   P5511) through one predicate shared by live writer and schema22 encode/
   decode, with the existing Save dispatch and atomic destination install.
   Preserve original bytes as usable inputs, including schema21 via C338;
   keep exact entry/target, RL_5 origin, reached XY, owner multiplicity,
   resources, no-requests/moves and scope checks. Do not generalize state,
   introduce another schema for the same field, or change separate
   `L10_1_e_L10_2`, fresh-launcher or other profile semantics.
3. Start with background-safe source and validating model checks. For any
   live desktop consumer, use the existing operator-away/idle and STOP
   gates before root/child creation; bind HWND/PID, foreground and focus
   before action and every pump, abort on user activity, and use target-
   window capture if needed. Do not reuse the C338 lift/focus/pump-then-
   check helper or use an effect to satisfy a failed gate. If unsafe
   or denied, continue background-safe work and mark the desktop/UI
   acceptance unverified; a check of the codec alone is not UI play.

## Intended consumer acceptance

- Open the pinned schema22 in the ordinary Commander Journey. Use the live
  page 7649 and offered 7651 at `L10_1_e_L10_5`; show Colonel2 → Colonel1,
  P5511, closed boundary and `532×1`, `812×1000`. Save to a new path through
  the actual Save control. Verify schema22 writes exact closed state, entry,
  presented XY and original distinct `l10_1`/`RL_5` origin `(2400,1125)`.
- In that same panel, Load the original scalar2 document, then Load the
  newly written scalar1 document. Show changed progress, reached XY and
  current Commander controls; consumed bytes must match the respective
  writer/source documents. Open the authored next page and choose an
  actually offered nonreward reply (expected 7644/7645; verify the source
  and actual offer). Compare the authored state change, P551 and exact
  owner/request/move rows without a rewind, extra grant or fixture
  injection. Nothing should write either checkpoint during Loads.
- Use one structurally valid schema22 negative that changes only the
  committed map to an unsupported value and reaches the actual committed-
  state guard. Refusal must preserve the old display/position/progress,
  current choice and file bytes. The next Load of the unmodified earned
  scalar1 file succeeds in the same session; place this negative before
  that positive, not in a second launcher. An independent GUI process,
  Restart replay and another cave circuit are not acceptance substitutes.

## Limits and review

- PORT_ONLY exact cave-side Commander boundary and two authored committed
  maps; no native/captured admission, world save or quest/debt claim.
- Review at N or early only on achieved outcome, material invalidation,
  necessary protected-file change or repeated equivalent failure without a
  useful in-plan alternative. Keep writer, both validators and intended
  consumer in this cycle. No separate proof/fixture-only cycle.
- No user prerequisite; `UA-C023-ATTACH` optional/deferred,
  `UA-OMO-VERSION` fulfilled. STOP, mode, owner and routing unchanged.

Latest review: `reviews/review-RE-C338.md`. Verify specialist execution
and `reviews/transitions/RE-C338-to-RE-C339.json`, align factual STATE
and activate; await one verified C338 closed-cycle reporter before 2220.
