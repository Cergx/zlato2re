<!-- re-plan {"cycle_id":"RE-C516","revision":1,"status":"active","type":"bounded runtime observation","global_milestone":"G3","baseline_iteration":2643,"review_baseline":2643,"N":1,"latest_review":"reviews/review-RE-C515.md","execution_status":"bounded","authorized_starts":1,"next_iteration":2644,"review_by_iteration":2644,"reporter_required":true} -->
# RE-C516 r1/G3 — One native return strike on the equipped hero

Both baselines 2643; N1; sole authorized start and review deadline **2644**.
Authorization: `runs/c515-c516/assignment.md`. C515 was a paused administrative
handoff, closed before iteration with zero starts, no carry-over and no reporter.
C514 reporting is settled. Default verifies the specialist execution and
`reviews/transitions/RE-C515-to-RE-C516.json`, aligns STATE and activates C516.
After live STOP, ownership and accounting gates, record
`python tools/re_workflow.py begin --iteration 2644` before substantive work.
One autonomous disposable game session at most; no `/loop`.

## Outcome and acceptance

Observe a native ordinary return strike from a non-hero attacker to the actual
equipped hero. In the same admitted calculator/factor invocation, join the confirmed
target and valid equipment handle to its resolved resource row (`F_ROW3 != 0`)
and the term actually computed from it (`[row+0x7c]` and the applicable
`F_TERM3`–`F_TERML` observations). If captured inputs suffice, persist a fresh
blind factor forecast before accessing that call's `FACTOR_RETURN`, then compare.
An outgoing hero strike, a miss without the factor path, an empty row, or an
unjoined sample does not establish this outcome. Record what was actually observed.

## Dependent gates

1. **Before launch: reverse observer preflight.** Reuse the C506 branch-aware
   schedule, not its hero-source or target-exclusion predicates. Bind and record
   actual attacker and target keys at `CALL_CALC` and `FACTOR_CALL`: require the
   same pair, source ≠ hero, target = hero, and `[ctx+0x14] == target` at the
   factor call. Carry the pair through event and return validation. Readiness
   must positively identify a present hero in this save and must not require
   Kotar. On a synthetic target, exercise the reverse pair on both empty and
   populated resource-row branches: the empty branch skips the term chain,
   the populated branch reaches its terms, and both capture `FACTOR_RETURN`
   on the independent slot. Require wrong-pair and mismatched-context refusals,
   with at most four hardware slots. Failure of any pre-launch gate = no launch.
2. **Load, confirm, then act.** The agent loads a disposable copy of the
   operator's second-menu-slot save. Menu position is not a filename or identity:
   confirm from save data and/or the loaded scene, and verify in the loaded
   session that Ilon and Zemfira are nearby and the hero is wearing the
   Platinum winter crossbow, Silver chainmail of agility and Light golden greaves
   of intelligence. Bind the actual hero key and worn items/equipment handles,
   then require READY before any combat input. Abort if save, scene, equipment
   or readiness cannot be confirmed; do not change equipment.
3. **Observe one qualifying return strike.** Use ordinary in-game actions to
   provoke a return strike on the hero. An outgoing strike on a companion is
   not the observation. Stop at the first qualifying inbound strike or at the
   session/safety stop; no second launch. Retain the same-call key/context,
   handle, row and computed-term evidence. If no suitable return strike occurs,
   record the first unmet condition and stop.
4. **Separate forecast from answer.** Give the forecast stage only that call's
   inputs, not computed answers or the full trace; prove it cannot access
   `FACTOR_RETURN` before the forecast is persisted. An inputs-only directory
   without an enforced access boundary is not proof. In a separate comparison
   stage, verify the committed inputs/forecast and the call identity (actual
   attacker, target and context; use session/thread/frame identifiers to
   disambiguate calls) before comparing. If inputs are insufficient, identify
   the first missing input; retain the observation without claiming a blind
   match. Record mismatches without tuning.

## Boundaries and close

Run only in `runtime/disposable/work`, while the operator is away, under
the existing idle/foreground/STOP gates. Abort on operator activity or gate
loss. No INT3, game code/data/save writes, equipment change, product change,
or `/loop`. Verify source and disposable save preservation and clean up
owned instrumentation/processes; do not touch protected roots.

Record `evidence/product-iteration-2644.json`, finish the sole durable start
honestly and request close/review at 2644 even if blocked. Activate the paused
administrative successor with both baselines 2644, schema-only N1, zero
starts, no own reporter and no carry-over. Dispatch and acknowledge exactly
one verified C516 reporter from its close inputs, then remain paused.
No new playable/admitted or PORT_ONLY behavior, native/port parity or measured
optimization is claimed by this observation. G3/G4 stay PARTIAL; RL_24, P55
and Diary remain parked; UA-C023-ATTACH stays optional.
