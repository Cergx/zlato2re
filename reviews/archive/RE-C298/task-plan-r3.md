<!-- re-plan {"cycle_id":"RE-C298","revision":3,"status":"active","type":"Restart publication and route retention on refusal","global_milestone":"G2","baseline_iteration":2156,"review_baseline":2158,"N":1,"latest_review":"reviews/review-RE-C298-r2.md"} -->

# RE-C298 r3 — Restart a calculated journey without losing play on refusal

## Outcome and accounting

Make the actual Tk Restart control a reliable transition from the earned forward
`l1_2` journey to a fresh playable `l1_3` start. A reached first-frame preparation
failure must not clear the earned state, strand its active selected exit route,
or leave a reset model behind the old image. An identical Restart retry must
publish a coherent fresh start and allow real Kotar play.

Original baseline 2156; completed starts/reports at 2157 and 2158 preserved
(2/10). Review baseline 2158; N1, first and review by 2159 before 2160.
C297 is closed PARTIAL.
This is about Restart, not timing proof for Load or another checkpoint profile.

## Consumer acceptance

1. Open the real calculated Tk journey. Load the held earned C285 schema16 via
   the existing stopped Load control. Use the current `tg_exit_L1_1.scr` row and
   actual `Approach selected exit`; require a positive scheduled step and a live
   callback while still in page-free `l1_2`. On the old path actuate Restart with
   a one-shot first fresh-frame compose failure, restore the real callable
   before raising, and record the reached model/presentation mismatch and/or
   stopped route that should have been retained. Do not infer reproduction
   from the source order or the injected diagnostic alone.
2. On the repaired build, the same reached Restart failure refuses without
   resetting the level/entry, Player, five earned progress fields or installed
   frame/selection/choices. Finish gating before the sample; no pump between
   Restart invocation and the refusal sample. The same active token and live
   Tcl ID remain pending; the same route advances on its callback without Stop,
   reselect, Load or handoff. Failure is distinguishable from an unreached hook.
3. Retry the same Restart control in that still-moving panel. Exactly one
   `restart` retirement removes the then-live callback before pumping Tk.
   Publish coherent fresh `l1_3` at [3354,643], cleared earned progress,
   fresh scene/markers, no page or stale selections. After pumping, no old
   step/handoff; use the actual Kotar offer and consume an offered reply in the
   fresh session. Compare to the fresh panel baseline apart from diagnostics.
   Preserve ordinary stopped Restart and the existing open-page refusal;
   no transition should write the held checkpoint.

## Dependent work

1. Reuse the old-build prefix, the product fix in `87f24d459`, and the
   then-live Tcl cancellation assertion in `731688e43`. Before the one
   focused desktop invocation, inspect the exact named C298 test and
   confirm it consumes the fresh baseline, brackets both Restart calls,
   asserts same-route advance, and invokes a distinct stopped Restart.
   Verify the held C285 schema16 producer before Tk/root creation:
   `runs/c255-acq-20261117T211611Z-17660-201400/exit-marker-shots/c285-moving-exit.journey`
   (`af8bf549abf2e796af74f029b3a0bda1253ad73c7e5359717c098d417b10cd8d`).
   Keep operator gates. Capture the actual fresh inspect/scene, markers,
   RGBA, actor/exit selections (model and Combobox value/index) and reply
   labels before Load. Load the journey and use a distinct stopped Restart
   from earned state in the same panel; compare to the fresh baseline,
   excluding the status diagnostic and entered checkpoint path. Reload
   the same file for the moving case.
2. After the actual selected exit Approach reaches a positive step, finish
   gating before sampling the fault preimage. Invoke Restart with the
   restore-before-raise first compose fault; compare the immediate
   refusal before any Tk pump. Include the nonempty selected exit, its
   Combobox value/index, choices, entry/Player/inspect/RGBA, and same
   MOVING token and pending Tcl ID. Explicitly pump for a greater index
   and changed position on that token's same selected route in page-free
   `l1_2`, with no intervening action or handoff; compare to the refusal
   sample rather than inferring progress from the retry gate.
3. After retry gating, capture the live retry ID and old events just before
   invoking the same Restart control. Require that exact pending ID to
   disappear before any pump. Join the fresh receiver/panel to the initial
   baseline and require exactly one appended `restart` stop and no later
   old event or index change through the observed pump window. Keep the
   actual Kotar offer/reply; test the named open-page refusal with the
   offer still usable. Compare original held-file bytes at refusal, after
   successful retry and after the final control. Retain measured boundary
   values/digests, not literal success flags. No additional due-time study,
   shared itinerary, new checkpoint profile or general publication rewrite.
   Change product only for a reached Restart defect in this scope.

## Boundaries and review

PORT_ONLY; no native start/movement/save parity, captured admission, new
checkpoint profile or promotion of C297's missing proof. Project incomplete.
Normal operator-away/foreground/idle/STOP, ownership, roles and OMP driver rules
hold. No user prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION
fulfilled. Review after this corrected acquisition against original
acceptance; do not repeat an unchanged case. Latest review:
`reviews/review-RE-C298-r2.md`. After parent verifies and applies the
revision, record the durable start for Iteration2159 before substantive work.
