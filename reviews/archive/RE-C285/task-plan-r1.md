<!-- re-plan {"cycle_id":"RE-C285","revision":1,"status":"active","type":"moving exit journey snapshot","global_milestone":"G5","baseline_iteration":2115,"review_baseline":2115,"N":3,"latest_review":"reviews/review-RE-C284-r2-close.md"} -->

# RE-C285 r1 — Moving exit journey snapshot

## Outcome and accounting

Enable a bounded supported earned journey to Save its live position while an
exit approach is MOVING, continue that same approach to its actual handoff,
and later stopped Load that exact document and resume offered play. Baseline
and review baseline 2115; next 2116; N3, review by 2118 before 2119.
This is distinct new behavior, not a C284 refusal finalizer.

## Dependencies and work

The ordinary panel's `journey_save` currently refuses MOVING motion kinds
other than ground or actor (`replay/input_play.py:6478`); inspect the actual
exit caller, callback lifecycle, supported earned profile and destination
before making the smallest supported change. Reuse C279's selected-exit route,
C284's validated journey identity/writer/loader and existing Player. Do not
serialize an exit goal, motion token, callback or an unproved native state.
Follow required source, producer, caller and reader dependencies within scope.

## Observable consumer acceptance

1. In one held graphical earned journey, initiate a supported exit approach,
   observe MOVING and live position, Save the current supported document, and
   join its saved identity, position and carried progress to the live state.
   The same original route continues to its actual selected handoff once and
   destination offered play; no early, duplicate or unintended handoff.
2. After stopping or reaching a supported context, Load that exact document
   through the ordinary panel: saved position and progress restored, no stale
   page, automatic resumed movement or unsolicited travel; actual offered
   play remains possible. Preserve open-page and unsupported-context refusals,
   actor/ground snapshot and Restart/fresh behavior.
3. At a reached actual writer publication fault during the exit approach,
   restore the real callable before raising; preserve target bytes, live
   receiver and active motion/callback as applicable, immediately retry the
   identical Save and continue the actual route. Do not infer general atomicity.

## Boundaries and review

Review on achieved outcome, material invalidation, necessary protected change,
repeated equivalent failures with no useful in-plan alternative, or after N3.
Local harness repair and needed producers/readers remain in scope. If the
available profile cannot represent the observed source or post-handoff Load
context, follow supported dependencies or report the exact limit; never invent
an entry, fallback or native behavior. Desktop only under operator-away,
foreground/idle and abort gates; immutable inputs and disposable/work
boundaries unchanged. PORT_ONLY; optimization UNMEASURED;
project_complete:false. UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled.
