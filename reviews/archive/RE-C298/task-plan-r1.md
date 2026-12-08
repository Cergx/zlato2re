<!-- re-plan {"cycle_id":"RE-C298","revision":1,"status":"active","type":"Restart publication and route retention on refusal","global_milestone":"G2","baseline_iteration":2156,"review_baseline":2156,"N":3,"latest_review":"reviews/review-RE-C297-r8-close.md"} -->

# RE-C298 r1 — Restart a calculated journey without losing play on refusal

## Outcome and accounting

Make the actual Tk Restart control a reliable transition from the earned forward
`l1_2` journey to a fresh playable `l1_3` start. A reached first-frame preparation
failure must not clear the earned state, strand its active selected exit route,
or leave a reset model behind the old image. An identical Restart retry must
publish a coherent fresh start and allow real Kotar play.

Baseline and review baseline 2156; first 2157, review by 2159 before 2160.
N3 for this interval; hard ceiling 10 unique starts. C297 is closed PARTIAL.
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

1. Bind `journey_restart`, `walk_restart`, the fresh-session reset fields
   (including in-place walker scene/XY), `prepare_journey_panel`, and the
   existing retirement authority. Source currently cancels first and ignores
   the failure return from final `render_journey_panel`. Treat the user-visible
   consequence as unverified until observed. Reuse C285's producer and the
   normal fresh Kotar route, not a reconstructed progress fixture:
   `runs/c255-acq-20261117T211611Z-17660-201400/exit-marker-shots/c285-moving-exit.journey`
   (`af8bf549abf2e796af74f029b3a0bda1253ad73c7e5359717c098d417b10cd8d`).
   Use one independently invocable case with file/operator pre-root gating;
   no shared C293/C296/C297 itinerary or native launch. Capture the old outcome
   before editing product; stop early if the hypothesis is refuted.
2. If reproduced, preserve the old receiver and route through the reached
   fallible preparation; retire only after successful Restart. Reuse the
   existing model and Tk authorities. Do not schedule replacement timers on
   refusal, copy the whole session, or broaden this to generic publication.
3. Drive the one focused fixed refusal/retry and actual fresh offer; reuse a
   reached existing ordinary control when it covers the path. Retain distinct
   old/fixed state and image observations, token/pending-ID joins, file digest
   and offered-reply outcome. Do not reproduce earlier checkpoint matrices.

## Boundaries and review

PORT_ONLY; no native start/movement/save parity, captured admission, new
checkpoint profile or promotion of C297's missing proof. Project incomplete.
Normal operator-away/foreground/idle/STOP, ownership, roles and OMP driver rules
hold. No user prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION
fulfilled. Review at N or allowed early conditions; a local harness failure does
not authorize a second broad route. Latest review: `reviews/review-RE-C297-r8-close.md`.
After parent verification, activation and acknowledged C297 reporting, record
the durable start for Iteration2157 before substantive work.
