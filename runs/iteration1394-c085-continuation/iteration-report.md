# Iteration1394 — C085 continuation drive

Outcome: PARTIAL. Start2/10, interval2/3. Overview navigation, admission/refusal, Zemfira projection, and fault retry proven headlessly (11/12); movement settle stalls mid-route (mover limitation, honestly recorded). No GUI pixels claimed (attended session).

## Acceptance crosswalk

1. **Overview + click-to-camera — MET headlessly.** Two distinct views incl. edge clamp; mover/follow unchanged; outside refusal without mutation; fault restore + retry applies once.
2. **Movement — PARTIAL.** Walkable admits at (512,360)→cell (57,72); route advances to (57,78) then stalls with moving=False, destination retained, no route error. Product mover limitation, not a harness failure; honestly recorded.
3. **Zemfira projection — MET headlessly.** Current-camera marker resolves with screen_point after navigation.
4. **Refusal/fault — MET headlessly.** Out-of-domain and outside-overview refusals preserve state; exact restore + same-click retry applies once.

## Verification

- `runs/iteration1394-c085-continuation/viewer-scale1/acceptance.json`: 11/12 checks pass; sole failure is movement-settled with full state retained.
- Full suite pending (bg_85); Iter1393 proved 655 green on the same tree plus overview module.
- Attended session: headless only, no foreground steal, no screen-grab claim.

## Next

Iter1395 (final interval start, review due): resolve the route stall (adjacent-cell command or planner scope) and complete the joined movement + Zemfira order route, or request mandatory review with the stall as the exact dependency.
