<!-- re-plan {"cycle_id":"RE-C518","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2644,"review_baseline":2644,"N":1,"latest_review":"reviews/review-RE-C517.md","execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"next_iteration":2645,"review_by_iteration":2645,"reporter_required":true} -->
# RE-C518 r1/G3 — One native return strike on the loaded managed hero

Both baselines 2644; N1; sole authorized start and review deadline **2645**.
Authorization: `runs/c517-c518/assignment.md`. C517 remained administrative
and was superseded with zero starts, zero reports, no carry-over and no reporter.
C516 reporting is settled. Default independently verifies the specialist
execution and `reviews/transitions/RE-C517-to-RE-C518.json`, aligns STATE,
activates, passes live STOP/ownership/accounting gates, and runs
`python tools/re_workflow.py begin --iteration 2645` before preparation.
At most one autonomous disposable game session; no `/loop`.

## Outcome and acceptance

Observe one native ordinary return strike from a non-hero source to the
confirmed equipped managed hero. Join the live worn equipment handle, actual
target, context, populated resource row and term actually computed from it in
one calculator/factor invocation. If inputs suffice, persist the factor
forecast before accessing that invocation's `FACTOR_RETURN`, then compare.
An outgoing hero strike, a miss without the factor path, an empty row or
an unjoined sample does not establish the populated-row outcome.

## Hard gates before any launch

1. Split the journal into three independent confirmations: (A) load
   completion with positive scene evidence, (B) managed-hero identification
   with its measured predicate and separate worn-equipment check, (C)
   observer READY. Log each separately with session identity, evidence and
   status; distinguish unconfirmed from not attempted. The scene read and load
   predicate must run without READY or a fixed hero key. Menu highlight or
   Activate is not load completion.
2. Run the same scene journal/resolver on **exactly two** synthetic inputs
   with no READY dependency: incomplete load (must not confirm load or hero,
   even with a plausible stale actor row) and loaded scene with a managed
   hero whose key is not 22 (must confirm load and resolve that key). Prove
   identity via a measured runtime hero-record signal, such as a readable
   hero name tied to the save or matched live equipment base UIDs 702/297/381,
   not a literal key or a copied save-only list. Record both input/output
   pairs and their SHA-256 digests. The control demonstrates journal behavior,
   not a successful live load or evidence of live worn gear.
3. Independently preflight the reverse observer parameterized by the resolved
   hero key. For hero key 22 and a non-22 key, exercise both the populated
   and empty resource-row branches with source ≠ hero and target = hero;
   verify wrong-pair and context mismatches refuse. Bind the same pair at
   `CALL_CALC` and `FACTOR_CALL`, require `[ctx+0x14] == target`, and carry that
   identity through entry, term and return. Reuse C516's branch-aware schedule
   and independent `FACTOR_RETURN` slot, not its fixed-key READY or
   READY-before-scene ordering. The populated branch must reach its terms,
   the empty branch must skip them, and both must reach the return using at
   most four hardware slots. Retain the preflight evidence for the actual
   observer to be used. **Any pre-launch gate failure means no launch.**

## One session, in order

1. Load a disposable copy of `slot1.sav`, the second menu slot identified by
   content, not row number alone. Independently log load completion and
   confirm the Ilon/Zemfira scene in the same live session.
2. Identify the actual managed hero from the live signal and bind its key.
   Verify worn Platinum winter crossbow, Silver chainmail of agility and
   Light golden greaves of intelligence and their live equipment handles.
   The save's base UIDs alone do not prove any item is worn. Do not change
   equipment.
3. Only then configure the observer for the resolved key and require
   same-session READY. If load, scene, hero, equipment or READY is not
   confirmed, name the first unconfirmed condition and stop before combat.
4. Provoke and capture at most one ordinary inbound return strike on the
   managed hero. Its outgoing strike does not count. Stop at the first
   inbound attempt or a session/safety stop; no repeat for a miss or empty
   row. For an eligible call, retain the actual source and hero target, context,
   valid handle, `F_ROW3` and the computed resource term (`[row+0x7c]` and
   applicable `F_TERM*` samples), joined by session/thread/invocation.
5. If inputs suffice, isolate the forecast stage from the answer and full
   trace; record the input and forecast digests before accessing that call's
   `FACTOR_RETURN`. Independently verify the access boundary, digests and
   same-call identity at comparison; record the result without tuning. If
   insufficient, name the first missing input and do not claim a match.

## Boundaries and close

Use only `runtime/disposable/work`, while the operator is away, under
existing idle/foreground/STOP gates. Abort on gate loss or operator activity.
Read-only RPM; hardware execution breakpoints only, no INT3, game code/data/save
writes, equipment changes, product changes or `/loop`. Verify pre/post SHA-256
of the source `slot1.sav` and its disposable copy and verify owned teardown.
No second launch or retry.

Record `evidence/product-iteration-2645.json`, finish the sole durable start
honestly and request close/review at 2645, even if blocked before launch.
Close blocked, partial or completed on actual evidence. Activate **RE-C519
r1/G3**, paused administrative handoff: both baselines 2645, schema-only N1,
zero starts, no carry-over and no own reporter. Dispatch and acknowledge
exactly one verified C518 reporter from its close inputs, then remain paused.
No new playable/admitted or PORT_ONLY behavior, native/port parity or measured
optimization is claimed by this plan. G3/G4 stay PARTIAL; RL_24, P55 and
Diary remain parked; UA-C023-ATTACH stays optional; `project_complete:false`.
