<!-- re-plan {"cycle_id":"RE-C281","revision":1,"status":"active","type":"paid journey exact owner multiplicity","global_milestone":"G5","baseline_iteration":2108,"review_baseline":2108,"N":3,"latest_review":"reviews/review-RE-C280-r3-close.md"} -->

# RE-C281 r1 — Exact paid-journey owner multiplicity

## Outcome and accounting

Protect the existing finite paid l10 journey Save/Load and continuation from
an unsupported duplicate Hero owner row being accepted as the exact earned
pair. Baseline/review baseline 2108; next 2109; N3, review by 2111 before
2112. C280 closed PARTIAL; this is a different saved-state integrity defect,
not renewed native-exit acquisition or retrospective C267 acceptance.

## Dependencies and work

The source-inspected `_paid_l10_pair` in `replay/placed_checkpoint.py` uses a
set of `(item_reference, amount)` and therefore collapses identical rows at
that guard. First follow actual paid writer and decoder/caller validations:
determine whether a duplicate can reach the guard and whether a later guard
already rejects it. Record the pre-fix observable boundary; do not claim
corruption or user reachability from the set alone. Reuse the supported earned
P543 payment and schema18 producer, existing checkpoint path and ordinary
journey consumer. Do not reconstruct payment by replay or invent owner rows as
legitimate play.

Implement only the supported exact multiplicity invariant at the correct
shared boundary, preserving valid pair/order semantics and existing resource
and ledger checks. If the actual route cannot carry a duplicate, retain the
reason and choose a non-vacuous boundary or report the limit; never bypass
production guards to pretend an ordinary user can create such a state. A
controlled malformed document or boundary intervention must be labelled as
such and join the actual consumer, not be called native gameplay.

## Consumer acceptance

1. An earned finite paid state saves and loads through the ordinary journey
   consumer, retaining Hero 812=995 and 532=1 exactly once each, recipient
   MON_1_0_1=5, distinct position/identity and genuinely offered continuation.
2. A duplicate-identical owner row reaches the relevant actual validation
   boundary on at least the supported Save or Load path and is refused; the
   immediately preceding session, target bytes and visible presentation remain
   intact. If an earlier real guard makes the defect unreachable, show that
   observed refusal instead and do not claim a product-visible pre-fix defect.
3. An identical valid retry succeeds and continuation does not duplicate the
   payment; preserve existing finite Restart/fresh and unsupported refusals.
   The regression must distinguish a set-only guard from exact multiplicity
   when that guard is actually reached. Keep native/world parity unsupported.

## Boundaries and review

Trace source and actual callers, then change and verify only the relevant
consumer and narrow affected tests. Local harness repair and necessary producer
work are in scope. Review on achieved outcome, material invalidation, necessary
protected change, repeated equivalent failures with no useful in-plan
alternative, or after N3. No proof-only finalizer or earlier-cycle promotion.
Native runtime only under existing operator-away, foreground/idle and abort
gates; immutable authoritative/legacy roots and disposable/work unchanged.
No new user prerequisite; UA-C023-ATTACH optional/deferred,
UA-OMO-VERSION fulfilled. Optimization UNMEASURED; project_complete:false.
