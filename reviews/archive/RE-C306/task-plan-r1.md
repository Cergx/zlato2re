<!-- re-plan {"cycle_id":"RE-C306","revision":1,"status":"active","type":"Calculated journey Dismiss recovery","global_milestone":"G1","baseline_iteration":2173,"review_baseline":2173,"N":3,"latest_review":"reviews/review-RE-C305-r2-close.md"} -->

# RE-C306 r1 — Keep a live dialogue offer when Dismiss refuses

## Outcome and accounting

The journey's Dismiss button must clear the page only when its replacement
frame can be prepared. Today `journey_dismiss` catches the domain call but
not `prepare_journey_panel`; `PlacedSession.dismiss` has already cleared the
view and retired delivery/presentation when compose runs. A refused compose
can leave a visible offer whose buttons no longer have a live page behind
them. Preserve the live offer on this refusal and let the same button retry.
Dismiss must not perform an authored farewell or commit its effects.

Cycle and review baseline 2173; N3, first 2174, review by 2176 before 2177.
Latest review: `reviews/review-RE-C305-r2-close.md`.

## Consumer acceptance

1. Enter through the actual calculated journey launcher, open Kotar normally
   and follow authored offered replies to the reachable page offering farewell
   13699 (reuse C293). With that page displayed, invoke the real Dismiss button.
   Inject a finite one-shot refusal at the actual compose for the cleared page,
   restoring the exact callable before raising. On the old path distinguish
   the still-painted unusable offer from a domain refusal before dismissal.
2. On the repaired path, the same fault leaves the same offer and usable
   reply controls with the installed frame and live delivery preserved; the
   refusal is visible. Neither the refusal nor recovery changes the inspected
   carried owner, committed variables, requests or diary. Retry the same
   Dismiss on the same panel. The visible page and buttons clear, delivery
   retires once, and no authored farewell/effects occur.
3. After successful Dismiss, a second Dismiss with no live page must report
   ordinary refusal without changing the installed frame or awarding effects.
   Then use the same real actor controls to reopen Kotar and take an offered
   reply; observe fresh usable play rather than a stale continuation.

## Dependent work

1. Bind the actual Dismiss button through `PlacedSession.dismiss`, `_retire`
   and `prepare_journey_panel`. Use its existing packaged route, no invented
   action or injected view. Reuse C293's compose fault and observer pattern;
   record the pre-fix player consequence with one gated Tk case.
2. Repair only Dismiss at the reached pre-publication compose edge. Reuse
   existing transition/publication state where it is a fit; keep retirement
   and explicit refusal semantics, not a second dialogue state store.
3. Check the retained offer, real same-button retry and subsequent offered
   play in the affected Tk consumer; update usage notes. No broad regression
   matrix or proof-only replay. Optimization UNMEASURED.

## Boundaries and review

PORT_ONLY calculated journey; this is not the main viewer's admitted initial
page Dismiss, C293's authored reply protection, or C305's window lifetime.
No automatic/native/captured admission or cancellation, change to authored
effects, audio-stop semantics or global render transaction. No protected
input change. Use the existing idle/foreground gates only while the operator
is away; otherwise work in the background without launching/focusing/capturing
Tk. No new user or driver gate; UA-C023-ATTACH remains optional/deferred,
UA-OMO-VERSION fulfilled.

After verified C306 activation, C305 reporting acknowledgement and live
STOP/owner/workflow preflight, `begin --iteration 2174` before substantive work.
Review on achieved outcome, material route invalidation, or by 2176 before
another start.
