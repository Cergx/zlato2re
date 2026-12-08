<!-- re-plan {"cycle_id":"RE-C303","revision":3,"status":"active","type":"Scene exit-marker approach and travel","global_milestone":"G4","baseline_iteration":2167,"review_baseline":2169,"N":2,"latest_review":"reviews/review-RE-C303-r2.md"} -->

# RE-C303 r3 — Preserve the stopped route when a marker cannot schedule

## Outcome and accounting

Scene exit clicks schedule the shared Approach. The held `l1_2 → l1_1`
marker works through Stop/retry; blocked-endpoint refusal keeps both the
visible selector and backing choice. Fix the late scheduler rollback:
`journey_publish_motion` captures the installed token as `before_motion`
but restores the optional live-retarget token on `after` failure. A
marker retry after Stop can therefore erase the installed STOPPED token.
Preserve both the stopped route and the pre-click selection when the
initial schedule fails. Keep the exact `l1_3` route bound and explicit
Take distinct. This is the same C303 outcome, not a new cycle.

Cycle baseline 2167; review baseline 2169; N2, first2170, review by2171
before2172. Completed2168–2169 and their reports stay counted (cycle2/10).
Latest review: `reviews/review-RE-C303-r2.md`.

## Consumer acceptance

1. Retain the held C285 `l1_2` rendered marker route: positive same-Player
   movement before travel, Stop in source, same marker, exactly one
   `l1_1` handoff and offered guardian2238/result3.0. In the focused
   changed route, compare earned owner, overrides, ordered quest requests
   and full installed diary/rows against pre-guardian arrival; afterward
   retain bracelet1019/1 and root482 and isolate the guardian's scalar.
2. Invoke the real marker with a previously installed STOPPED token, an
   eligible nonzero path, and prior selector state distinguishable from
   the clicked row (a different current selection or a naturally blank
   selection). Fail only the first actual motion-scheduling `after`
   after observing the clicked selector and staged token. At event
   return before pumping or refresh, compare both motion references,
   token state/progress, source/Player/XY, visible values/index/text and
   backing choice. No staged timer, direct travel or harness restoration
   of product state. Restore the fault callable and retry the same
   marker: the normal route schedules and reaches the named destination.
   Retain the early blocked-endpoint witness and existing open-page,
   ambiguous-hit, active-marker and explicit ground-retarget semantics.
3. Retain the actual fresh/Restart `l1_3` marker binding: `tg_exit_L1_2.scr`,
   `exit-select` `[28,2935]`, `L1_2_e_L1_3`, executable `walk-exit` row.
   The existing planner returns no reachable supported endpoint in the
   observed run; this is not a missing walk point. On the same focused
   route record starting XY and preserve refusal/no motion plus explicit
   Take to `l1_2`/priest5224. Only accept a marker handoff if the exact row
   yields a supported, same-Player scheduled walk; otherwise criterion3
   stays PARTIAL. Keep terminal `exit-select` behavior separate.

## Dependent work

1. Use the existing focused Tk marker case and held C285 input. Reuse
   the real click and Stop; make its one-shot scheduler fault distinguish
   the reached late edge from the earlier endpoint refusal.
2. Repair the shared publisher to restore the installed pre-call token
   on scheduling refusal. Do not conflate rollback with active-token
   retirement. Keep the r2 selector restoration and C295 handoff
   authority; no Take fallback or changes to planner policy.
3. Run the affected consumer once through the fault, identical retry and
   offered play. Retain actual snapshots for the named comparisons and
   separate the guardian destination from the later priest destination.
   Update affected usage notes. No broad suite or verification-only
   follow-on iteration after the concrete defect is fixed.

## Boundaries and review

PORT_ONLY; the current footprint/lattice approach is not a native trigger or
landing predicate. No new encounter, reachability/occupancy/landing algorithm,
map geometry, checkpoint format, audio, native/captured parity or optimization
claim. No new driver or role changes. Keep existing foreground/idle/ownership
gates, use no real audio, and preserve STOP. UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled. No user-only prerequisite.

After verified same-cycle revision and live preflight, record
`begin --iteration 2170` before substantive work. Review at N or a
standard early gate. Once late rollback is fixed, close PARTIAL if no
supported `l1_3` marker walk exists; do not spend another start on missing
evidence alone. No reporter for this revision.
