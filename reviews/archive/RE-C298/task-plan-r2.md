<!-- re-plan {"cycle_id":"RE-C298","revision":2,"status":"active","type":"Restart publication and route retention on refusal","global_milestone":"G2","baseline_iteration":2156,"review_baseline":2157,"N":1,"latest_review":"reviews/review-RE-C298-r1.md"} -->

# RE-C298 r2 — Restart a calculated journey without losing play on refusal

## Outcome and accounting

Make the actual Tk Restart control a reliable transition from the earned forward
`l1_2` journey to a fresh playable `l1_3` start. A reached first-frame preparation
failure must not clear the earned state, strand its active selected exit route,
or leave a reset model behind the old image. An identical Restart retry must
publish a coherent fresh start and allow real Kotar play.

Original baseline 2156; one completed start/report at 2157 preserved (1/10).
Review baseline 2157; N1, first and review by 2158 before 2159. C297 is closed PARTIAL.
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

1. Reuse the recorded old-build fault and the product repair in `87f24d459`.
   Run only the independently invocable fixed Restart case, with operator and
   held-file pre-root gating. Use the earned C285 producer:
   `runs/c255-acq-20261117T211611Z-17660-201400/exit-marker-shots/c285-moving-exit.journey`
   (`af8bf549abf2e796af74f029b3a0bda1253ad73c7e5359717c098d417b10cd8d`).
   Record the initial fresh panel before Load: named earned-progress fields,
   scene/markers/RGBA, actor/exit selectors and choices. Use one true stopped
   Restart from the loaded journey, then load the same file for the moving case.
2. After all gating, immediately before the fault, sample the moving receiver.
   Compare the matching immediate refusal sample without a pump: reuse inspect
   and RGBA checks; assert the nonempty exit choice, visible selector value/index
   and choice contents. Then pump until that same token advances observably on
   the old selected route, still in page-free `l1_2`, without another action.
3. Complete retry gating first. Immediately before the same actual Restart,
   recapture the current MOVING token's then-live Tcl ID and verify `after info`;
   require that exact ID absent before the next pump. Check one `restart` stop
   and unchanged old-route events apart from retirement after the observed pump,
   with no handoff. Compare the fresh receiver and panel with the initial
   baseline, excluding action diagnostics and the entered checkpoint path.
   Through actual Kotar play, attempt Restart with the page open, require the
   named refusal and preserved offer, then choose an offered reply. Compare
   held-file bytes at the end as well as at refusal. Retain concrete samples,
   not constant booleans. No requirement for a separate timer due-time study.
   Change product only for a reached Restart defect; no shared itinerary,
   new timer, new profile or general publication rewrite.

## Boundaries and review

PORT_ONLY; no native start/movement/save parity, captured admission, new
checkpoint profile or promotion of C297's missing proof. Project incomplete.
Normal operator-away/foreground/idle/STOP, ownership, roles and OMP driver rules
hold. No user prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION
fulfilled. Review after the one corrected acquisition; no serial proof replays.
Latest review: `reviews/review-RE-C298-r1.md`. After parent verifies and applies
the revision, record the durable start for Iteration2158 before substantive work.
