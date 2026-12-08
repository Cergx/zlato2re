<!-- re-plan {"cycle_id":"RE-C298","revision":4,"status":"active","type":"Restart publication and route retention on refusal","global_milestone":"G2","baseline_iteration":2156,"review_baseline":2159,"N":1,"latest_review":"reviews/review-RE-C298-r3.md"} -->

# RE-C298 r4 — Restart a calculated journey without losing play on refusal

## Outcome and accounting

Make the actual Tk Restart control a reliable transition from the earned forward
`l1_2` journey to a fresh playable `l1_3` start. A reached first-frame preparation
failure must not clear the earned state, strand its active selected exit route,
or leave a reset model behind the old image. An identical Restart retry must
publish a coherent fresh start and allow real Kotar play.

Original baseline 2156; completed starts/reports 2157–2159 preserved (3/10).
Review baseline 2159; N1, first and review by 2160 before 2161.
Criterion 1 is retained; acquire the missing criterion 2/3 joins, not another
old-build run or an unchanged r3 invocation.
Latest review: `reviews/review-RE-C298-r3.md`.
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

1. Preflight the actual diff of
   `TestTkJourneyPanel.test_zzzzzzzzzzzzzz_c298_restart_publication`. Reuse the
   old-build prefix and the product repair in `87f24d459`. Set
   `C298_SCHEMA16_DOC` to the held C285 producer below and verify the exact
   regular file and hash before Tk/root creation; an env skip is not a pass.
   `runs/c255-acq-20261117T211611Z-17660-201400/exit-marker-shots/c285-moving-exit.journey`
   (`af8bf549abf2e796af74f029b3a0bda1253ad73c7e5359717c098d417b10cd8d`).
   Retain one detached capture reused at the three Restart boundaries:
   actual inspect/entry/Player/scene, scene marker contents, installed RGBA
   digest, actor/exit model choices and live Combobox values/indices, reply
   labels. Use the existing Tk selector discovery; capture without pumping
   and compare contents, not regenerated widget or image IDs. Require the
   inspected progress keys explicitly, not equal `.get()` defaults. Sample
   the initial page-free panel, Load the earned file while stopped, confirm
   the earned state differs, invoke stopped Restart and compare to that fresh
   sample (except status and entered path); then reload the same file.
2. Use actual selected exit Approach to reach a positive step. For Restart
   refusal, **gate → sample the earned receiver and pending ID → arm
   restore-before-raise compose fault → invoke Restart → sample**, without
   updates in between. Compare the nonempty chosen exit's live selector,
   labels, model/frame, same MOVING token and same pending ID, as well as
   checkpoint bytes. Pump explicitly until both index increases and Player
   position changes; require the same token/selected exit, page-free `l1_2`
   and no handoff, without another action.
3. After retry gating, capture the live ID and detached old events. Invoke
   the same Restart; before any pump require exact ID removal, exactly one
   appended `restart` stop and the full fresh-baseline match. After the
   existing bounded pump window require unchanged retired events/index,
   no handoff, and no stale page/selection. Use the actual Kotar offer,
   named open-page Restart refusal and consume the still-offered reply.
   Compare held-file bytes at refusal, retry and the final control. Retain
   measured boundary snapshots/digests, not the byte-identical r1–r3 summary
   shape. Confirm these call/sample orders and assertions in the diff before
   the one focused desktop invocation. Fix product only for a reached defect
   in this scope. No new timer due-time study or checkpoint profile.

## Boundaries and review

PORT_ONLY; no native start/movement/save parity, captured admission, new
checkpoint profile or promotion of C297's missing proof. Project incomplete.
Normal operator-away/foreground/idle/STOP, ownership, roles and OMP driver rules
hold. No user prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION
fulfilled. Review at 2160 against original criteria 1–3; return measured
gaps honestly if the changed case cannot supply the joins. No unchanged
rerun or Restart-proof successor. After parent verifies and applies the
revision, record the durable start for Iteration2160 before substantive work.
