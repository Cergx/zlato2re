<!-- re-plan {"cycle_id":"RE-C278","revision":1,"status":"active","type":"save a moving journey snapshot","global_milestone":"G5","baseline_iteration":2101,"review_baseline":2101,"N":4,"latest_review":"reviews/review-RE-C277-r2-close.md"} -->

# RE-C278 r1 — Save the last presented journey position while moving

## Outcome and accounting

Allow the ordinary journey Save action during a supported active ground route
to save the last presented position and earned progress without stopping or
duplicating the movement. Loading the snapshot after ordinary Stop must restore
that position and allow actual offered dialogue. This is new PORT_ONLY
persistence behavior, not a finalizer or retrospective C277 acceptance.

Baseline/review baseline2101; next2102; N4, review by2105 before2106; hard
cycle maximum10 unique starts. C277 CLOSED PARTIAL, two starts. Its
selected-actor Go replacement defect and original recovery gaps remain deferred,
not relabelled as this persistence task. Use ground motion only for this outcome;
do not rely on or claim corrected selected-actor replacement.

## Producers and dependent work

Inspect the existing Save profile selection and actual checkpoint writer,
same-Player scheduler, last-presented position and supported Load consumer.
Reuse a supported earned journey profile, atomic writer and existing current
scene; no mid-route or callback state in the checkpoint, invented coordinate
or alternate save format. A Save failure must leave the active route and old
file coherent; do not silently cancel the route. Load while moving may continue
to refuse; no native save semantics claimed. If an active context lacks a
supported profile, retain its precise refusal and use a supported context.

## Consumer acceptance

1. In one held ordinary panel earn supported progress, start a multi-step
   ground route and invoke Save at an actual presented intermediate XY. Retain
   the active token/callback and state, exact saved document and profile, and
   prove the same route continues without duplicate steps. Stop; Load the
   document at the normal supported boundary; observe saved scene/XY/progress
   and consume a genuinely offered dialogue reply using the real consumer.
2. From an active route reach the real fallible writer/publication boundary,
   with an existing file sentinel or earlier document. Restore the exact
   callable before raising; observe unchanged file bytes, Player/scene/XY,
   earned state, token and owned callback immediately, then retry the same
   Save action on the same receiver. Prove route continuity and no duplicate
   completion. Refuse safely where an honest recovery cannot be supported.
3. Preserve held Kotar state, supported travel and Inventory/Journal readouts,
   Stop and Restart/fresh offered play. Record open-page and unsupported
   profile behavior without claiming general checkpoint or world-save support.

## Boundaries and review

Run changed scenario and affected narrow checks only; no full suite or generic
fault matrix. Per-effect away/idle/foreground gates; background skips before
desktop effects. All writes inside resolved project_root, immutable inputs,
runtime only disposable/work. No native occupancy/admission, movement timing,
save, input, world or whole-game parity claims. Optimization UNMEASURED absent
fixed-baseline measurement. No synthetic arrival or fake offered page. Local
harness and producer repairs stay in-plan. Review at N, achieved outcome,
material invalidation, necessary protected change, or repeated equivalent
failures without a useful in-plan alternative. No user prerequisite;
UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled. STOP/mode/owner/
roles unchanged; project_complete:false.
