<!-- re-plan {"cycle_id":"RE-C318","revision":1,"status":"active","type":"Calculated Journey Load during scheduled ground or actor motion","global_milestone":"G5","baseline_iteration":2191,"review_baseline":2191,"N":3,"latest_review":"reviews/review-RE-C317-r1-close.md"} -->

# RE-C318 r1 — Load an earned checkpoint during ground or actor motion

## Outcome and accounting

Make ordinary **Load journey** replace an in-flight ground or actor route
with the saved closed `l1_2` position/progress, without first using Stop.
`journey_load` currently rejects both kinds before reading the file.
The existing exit-only branch installs and prepares before retiring its
route. C278/C283 permit moving Save but only prove a separate stopped Load.
On refused Load the old motion must remain usable; after success the old
timer and any outstanding ground destination must not survive.

Baseline/review baseline 2191, N3. First start 2192; review by 2194 before
2195. Whole-cycle maximum 10 unique starts. Begin durably; failed,
research-only and interrupted starts count. C317 is archived and must be
reported and acknowledged before C318 substantive work.

## Intended consumer acceptance

1. Reuse the earned schema16 `L1_2_e_L1_3` document from C285, with source
   `[3846,583]`, verified before use. Reach both a positive-step scheduled
   free-ground click and a positive-step selected `L0.P741_priest1` Go
   on normal Tk controls, in the same established route context. For
   each, the ordinary Load must act while the panel is page-free, XY
   differs from the file and a real token callback is pending. Bind the
   old guard to this case (source or reached prefix); no fake MOVING
   token, direct model Load, or pre-Load Stop.
2. On the ground route, after the file's different Player/XY is staged
   and before the candidate photo is published, refuse the real photo
   constructor once and restore it before raising. Join immediate
   pre-invoke, reached fault and post-return samples without a Tk pump
   around the handler: same source Player/scene/XY, live token/index,
   pending Tcl ID, exact installed photo/RGBA, goal/marker and choices,
   five earned progress fields, and checkpoint bytes. Observe same-token
   progress afterward; retry the same path while still moving, without
   Stop or reselection.
3. On successful moving Load for each kind, require saved entry/XY and
   detached `current_owner`, `committed_overrides`, `quest_requests`,
   `calculated_diary` and `calculated_diary_rows`, a page-free published
   frame, and no obsolete ground goal or marker. Record the old Tcl ID
   immediately before invoke and confirm its removal before any pump;
   compare token events through its recorded former due bound (no old
   step or actor opening). Exercise actual selected Priest Go and
   offered 5224/568 from the loaded state, checking earned progress and
   bracelet 1019×1. Keep the C297 exit route, stopped Load and open-page
   refusal contracts; no separate profile matrix or native comparison.

## Dependent work and boundaries

- Reuse C285's retained file
  `runs/c255-acq-20261117T211611Z-17660-201400/exit-marker-shots/c285-moving-exit.journey`
  (SHA-256 `af8bf549abf2e796af74f029b3a0bda1253ad73c7e5359717c098d417b10cd8d`);
  C278/C283 ground/actor sources (`evidence/product-iteration-2103.json`,
  `evidence/product-iteration-2113.json`), C317 positive Priest route,
  and C297's real Tcl cancellation and staged-load contract. No producer,
  C317, or C297 proof-only replay.
- Keep existing profile dispatch, source readers, scheduled tick ownership
  and guards on other conflicting controls. Stage a Load frame without
  the old ground goal; publish goal retirement with successful Load only.
  Do not allow arbitrary MOVING kinds, open-page Load, mid-publication
  widget rollback, new schemas or native/world-save claims.
- Migrate the existing moving-ground Load expectation in
  `tests/test_tk_journey_panel.py` with the new contract; retain its
  other conflicting-action guards. Verify only changed behavior and the
  named consumer, with armed-context refusal/retry rather than a suite.
- PORT_ONLY. Require live STOP/control, owner and operator idle before Tk
  creation/focus. Verify foreground HWND/PID and unchanged last-input
  tick immediately before actual generated control delivery or capture.
  Abort on mismatch/new input; skip before creating windows while
  attended. Retain the real callback ID/deadline and immediate samples
  in the focused run; generated Tk is not physical input.
- Review early only on achieved outcome, material route invalidation,
  necessary protected writes, or equivalent failures with no useful
  in-plan alternative. Immediate safety stops apply. No user prerequisite;
  UA-C023-ATTACH optional/deferred and UA-OMO-VERSION fulfilled.

Latest review: `reviews/review-RE-C317-r1-close.md`. Default verifies
specialist execution and transition, aligns STATE, activates C318, then
dispatches one C317 reporter with fresh `recorded_utc`. Acknowledge before
durable begin 2192. STOP/mode/owner/roles/LOOP unchanged.
