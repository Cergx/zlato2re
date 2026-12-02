<!-- re-plan {"cycle_id":"RE-C514","revision":1,"status":"active","type":"bounded static observation","global_milestone":"G3","baseline_iteration":2642,"review_baseline":2642,"N":1,"latest_review":"reviews/review-RE-C513.md","execution_status":"bounded","authorized_starts":1,"next_iteration":2643,"review_by_iteration":2643,"reporter_required":true} -->
# RE-C514 r1/G3 — Find a concrete non-empty factor-resource state

Both baselines 2642; N1. Only authorized begin and mandatory review:
2643. This is the first of up to two background combat cycles in
`runs/c513-c514/assignment.md`. No start or report carries over from
C513, which was administrative and has no reporter.

## Outcome and acceptance

1. **Priority: name one concrete ordinary-attack scenario whose factor
   lookup uses a populated resource row.** Start at `FUN_1400a870`:
   resolve the relevant `+0x20/+0x1c/+0x24` handle getters and the
   `+0x28(handle)` row lookup through the `[row+0x7c]` consumer. Trace
   the getter to the actor/equipment field and its loader or writer.
   Join the field to a retained save/scene, acting and target actor
   identities, the relevant equipment state, and the static resource
   row. Cite the source identities, record keys/offsets and observed
   values that establish a valid handle and populated row on this
   ordinary attack. Distinguish a non-null row from a nonzero term;
   neither a synthetic row nor an item label alone establishes reachability.
   Specify, but do not acquire, the resolving native observation:
   one admitted draw-path attack in that initial state, with source,
   target and factor context joined to the same call, a valid handle,
   non-null row and the `[row+0x7c]` read/branch rather than the
   empty-row bypass. A statically supported candidate is not a native
   capture, parity or playable acceptance.
2. **Fallback only if no concrete state is proved.** Record precisely
   which retained saves, SEF/SDB and actor/equipment records were
   inspected, the control for the join, and the first missing
   field/value/link; do not infer that the full branch is unreachable.
   On the pinned saved C510 invocation, calculate the pre-round f32
   bits for factor 21 and draw 7, and the rounded magnitude. Compare
   against same-invocation `FACTOR_ROUND` and `FINAL_ADD.rounded_check`,
   separating any addend from the stored event magnitude. Compare
   against retained factor-22 evidence (C496 has a direct factor
   return); prefer raw values to rounded prose. Apply one decoded
   formula without tuning. State exactly what matches and any precision
   discrepancy; this checks the recorded ordinary-attack branch across
   two factors, not every branch or a target LIFE/ENERGY delta.

## Reuse and execution boundary

Use the retained binary excerpts, resource readers and save/actor data;
the C502/C510 `-1` handles and `row3=0` are empty-path controls. C506's
synthetic populated row is observer qualification only. The C510 trace
`runs/iteration2641-c510/phaseb/hits.jsonl` is pinned by
`evidence/product-iteration-2641.json`; the C496 comparison is indexed by
`reviews/archive/RE-C496/iteration-reports.md`. Do not re-run or re-open
the Kotar, guard or C512 investigations. No target-game launch, debugger,
INT3, input, game/fixture/save writes, product change, or `/loop`. Keep
mode, STOP, owner and role mappings unchanged. No user action is required
for this iteration; UA-C023-ATTACH remains optional.

Default verifies and binds the strategist result, verifies/activates
`reviews/transitions/RE-C513-to-RE-C514.json`, confirms `reporting:null`
and passes the live STOP/ownership/accounting gates. Record durable
begin 2643 before substantive work. Retain the finding and provenance in
`evidence/product-iteration-2643.json`, finish once, and close/review
at 2643 even if acceptance is partial or blocked. Activate a paused
administrative successor (both baselines 2643; zero starts, no carry-over,
no own reporter), then dispatch and acknowledge exactly one C514 reporter
using the later close inputs. Only open a distinct second background
cycle if the review identifies a useful next step that needs no game
launch. If the necessary next step for the populated row requires a
launch, stop after reporting and name the single operator action.
No new playable/admitted behavior or measured optimization; G3/G4
remain PARTIAL; RL_24, P55 and Diary stay parked.
