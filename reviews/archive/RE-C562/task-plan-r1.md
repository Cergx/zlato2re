<!-- re-plan {"cycle_id":"RE-C562","revision":1,"status":"active","type":"bounded native memory-derived actor hover","global_milestone":"G3","baseline_iteration":2666,"review_baseline":2666,"N":1,"latest_review":"reviews/review-RE-C561.md","execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C562_same_driver_native_fixture_offline_pass_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2667,"review_by_iteration":2667,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->
# RE-C562 r1/G3 — Bounded native memory-derived actor hover

Both baselines 2666, N1 under hard max 10. Only start 2667 is authorized.
One bounded harness correction and zero or one disposable game session;
the session is conditional on offline qualification and the shared gates.
Nothing carries over from the C561 administrative pause.

## Outcome and acceptance

In verified `slot1`, the native hover at one pre-recorded memory-derived
point must pick the exact live Zemfira Client record used in the calculation
(unique type2 ID2 decoded as `Земфира`, joined to unique Server type2 key2).
One cursor-only clear-ground control after a match must return a fresh
native no-actor result. A point on screen, a screenshot alone, the right ID
with a new pointer or a different hit on ground is not acceptance.

## Required work and checkpoints

1. **Qualify the actual driver offline.** Reuse the C560 driver/reader and
   verified `slot1` load gates as references; leave the retained C560 artifacts
   unchanged. Pin the C896 and C901 native table captures as independent
   positives. Use their captured values at the driver/reader input; label
   reconstructed CP1251 bytes as such if only the decoded name was retained.
   Do not derive the fixture name from the code's expected value. Require
   exactly one Client ID2 **before** checking the decoded name, then exactly
   one Server key2. Refuse Latin `Zemfira` or any other wrong name; exercise
   missing and duplicate ID2 and missing and duplicate Server key2 separately.
   Include a duplicate ID2 with a different name to catch name-first filtering.
   Stage and persist a bounded census of both tables before filtering for
   acceptance, even on refusal: occupied slots, available row identifiers,
   pointers, type and name where applicable, counts and any read/truncation
   limits. An incomplete read cannot establish uniqueness. In that same
   driver, qualify stable and grid-drift samples, cursor mismatch,
   post-hover replacement pointer and fresh-null versus stale or different
   actor at ground. Keep the written outcomes, not just exceptions or asserts.
   Exact-build preflight must pin the qualified driver and inputs. If offline
   is not green, finish with zero game sessions.
2. **At most one live session.** With STOP, ownership, idle and fresh
   foreground/geometry gates satisfied, verify `slot1` load and the current
   scene rather than accepting menu selection alone. Tie one client frame
   and current client geometry to a coherent same-session sample of actor
   pointer, position, grid, camera and viewport origin; reject drift or
   ambiguous identity. Before moving the cursor, persist the exact client
   point, the expected record/pointer/key, sample and source of the formula
   or any correction. Name the point as anchor or sprite; do not treat an
   unproven offset as known. Require a safe, unambiguous in-playfield point.
   Deliver one target hover without a click. Verify the actual cursor
   position and fresh native hit against the **same pointer used for the
   calculation**, not merely an ID2 record found after input. Only after a
   match, move the cursor once to safe clear ground in the same scene;
   verify actual cursor position and a fresh `owner+0x418` null/no-actor
   result. A stale hit, another actor, unresolved non-null pointer or read
   failure cannot count. Do not copy C560's Space/combat-entry action into
   this hover-only check.
3. **Stop on the first refusal or mismatch.** Persist the proposed point,
   frame, observed pointer/key and exact stage (or why a field is
   unavailable), without sweeping alternatives or repeating input. Verify
   owned exit, unchanged saves/checked files and scoped settings restoration.
   Finish 2667 at the observed outcome and review at N1 without another start.

## Boundaries

No actor clicks, attacks, retry, relaunch, internal handler calls, request
substitution, color search, full-screen scan, game-memory writes, port edits
or `/loop`. Use only the protected-input/disposable-runtime envelope and
preserve mode, STOP, owner, roles and factual history. A pass establishes one
native pick/control at one scene/point, not general projection, playable/admitted
or PORT_ONLY behavior, native/port parity or an optimization result. G3/G4
remain PARTIAL; RL_24/P55/Diary remain parked; `project_complete:false`.
No user action is needed; `UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C561.md`.
Sources: `runs/c561-c562/assignment.md`, `reviews/review-RE-C560.md`,
`evidence/product-iteration-2666.json`, `evidence/product-iteration-896.json`,
`evidence/product-iteration-901.json` and their retained route observations.
