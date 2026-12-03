<!-- re-plan {"cycle_id":"RE-C560","revision":1,"status":"active","type":"bounded native memory-derived actor hover","global_milestone":"G3","baseline_iteration":2665,"review_baseline":2665,"N":1,"latest_review":"reviews/review-RE-C559.md","execution_status":"bounded","operator_session_authorization_required":false,"authorized_starts":1,"counted_iterations":0,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"C560_same_driver_offline_qualification_exact_build_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2666,"review_by_iteration":2666,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true,"loop_allowed":false,"retry_allowed":false,"relaunch_allowed":false} -->
# RE-C560 r1/G3 — Bounded native memory-derived actor hover

Both baselines 2665; N1 under hard max 10. Only iteration 2666 and
at most one conditional disposable game session are newly authorized.
No carry-over, retry, relaunch or `/loop`.

## Outcome and acceptance

Determine whether one client point computed from live game state, not
from the blouse, hits Zemfira in the native cursor-result path after
verified `slot1` load and combat entry. Accept only if the synchronized
snapshot and pre-input point are retained, the cursor reaches that point,
a fresh `owner+0x418` points to the exact live Zemfira record, and one
move to verified free ground in the same scene produces a fresh no-actor
result. A ground anchor may not be a point on the figure. An ambiguous
projection, unsafe point, delivery mismatch, pick miss, wrong actor or
stale/unavailable sample is not a pass. Report the first missing input
or failed link without picking another candidate.

## Required work and checkpoints

1. Default verifies/binds the strategist bridge and verifies the ready
   transition, aligns the sole STATE NEXT at 2665, and activates C560
   without C559 reporting. C558's result is already acknowledged.
   Recheck STOP, ownership, pause and workflow gates; durably begin only
   2666 before substantive preparation.
2. Reuse the verified C556 disposable `slot1` load/managed-hero and
   combat-entry gates. Qualify the exact session driver offline before
   launch: verify the acquisition and point-calculation path and that
   ambiguous, stale and outside-playfield/edge cases withhold pointer
   delivery. Verify exact build and copy provenance. If preparation or a
   live unattended launch gate refuses, retain the refusal; do not launch.
3. In the sole session, independently confirm loading the `slot1` copy
   (menu selection is not load), managed hero key 1/LIFE 80 and combat
   after one released Space (AP bar plus same-hero flags; not a turn
   verdict). Require the unique occupied live Client ID2 record to name
   Zemfira and join it to Server key2. Retain one coherent pre-hover
   snapshot: record/pointer, position (`+0x18/+0x1C`) and grid (`+0x3C0`),
   camera (`+0x9590/+0x9594`), viewport origin (`+0x95BC/+0x95C0`), same
   owned client frame and fresh client-to-screen geometry. Bind values
   to the frame with a same-frame association or stable bracketed reads.
   Unproved coherence, identity or units block the point.
4. Compute and write one client point before moving the cursor; retain
   raw inputs, units, transform and rounding, declare ground anchor or
   point on the figure, and cite the source of each correction
   (including any figure offset). Do not assume a zero viewport origin,
   import a port formula or fit an offset to the blouse. If the point is
   unambiguous and strictly inside the playfield clear of HUD, minimap
   and scroll edges, recheck owned foreground, idle/physical-input guard
   and fresh geometry, then move directly once, without clicking. Verify
   actual cursor position and fresh `owner+0x418` pointer equality to
   the same live ID2 record. With the scene/geometry still valid and
   the same gates green, move once to a known clear-ground point, verify
   its actual cursor position, and read the fresh no-actor result. A
   different actor or stale value does not clear the control. Retain
   refusal/miss and do not adjust, scan or retry either point.
5. Preserve raw readings, timestamps, client frames, pre-input point,
   delivery and cleanup evidence under `runs/`. Verify saves and checked
   settings against their preimages, scoped HKCU restoration and owned
   exit. Finish 2666 once at the observed outcome; review at N1 or an
   earlier material/safety stop. After closure verify and acknowledge
   one C560 result; no further start or session is authorized here.

## Boundaries

Game runtime only under `runtime/disposable/work`; no writes to protected
inputs. Only known load-menu navigation may click. No scene/actor
clicks, attacks, character steps, turn pass, second Space, process
memory writes, internal handler calls, request substitution, color
search or full-screen scan. Stop safely on physical operator activity,
lost foreground or ownership, stale geometry or unsafe playfield point.
No second launch even if the first session refuses before the hover.
Do not change saves, mode, STOP, ownership or roles.

Native observation only: not click/attack proof, a generalized
projection, new playable/admitted or PORT_ONLY behavior, native/port
parity or measured optimization. G3/G4 stay PARTIAL; RL_24/P55/Diary
stay parked; `project_complete:false`. No user action required;
`UA-C023-ATTACH` stays optional.

Latest review: `reviews/review-RE-C559.md`.
Sources: `runs/c559-c560/assignment.md`, `reviews/review-RE-C556.md`,
`reviews/review-RE-C558.md`, `evidence/product-iteration-2665.json`.
