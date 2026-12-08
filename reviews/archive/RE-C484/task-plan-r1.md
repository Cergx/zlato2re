<!-- re-plan {"cycle_id":"RE-C484","revision":1,"status":"active","type":"bounded read-only static combat admission trace","global_milestone":"G3","baseline_iteration":2627,"review_baseline":2627,"N":1,"latest_review":"reviews/review-RE-C483.md","authorized_starts":1} -->
# RE-C484 r1/G3 — One ordinary attack: static admission to calculator selection

## Outcome and budget

Trace one ordinary attack on a legal target from the Client action through
the host and Server to the exact action/resource row and calculator branch
that consume it. This addresses C482's first unbound link; its guarded
calculator-to-consumer trace is prior work, not an observed attack. C483
was a zero-start administrative handoff and did not add combat behavior.
Baseline and review baseline 2627; N1, exactly one authorized substantive
start (2628 after verified activation, verified/acknowledged C483 reporting
and live gates). Review after that start, regardless of outcome, or early
on a material scope invalidation or a necessary protected-file change.
Immediate safety stops apply. No extension, second start or further
substantive cycle under this authorization.

## Reuse and dependent trace

Use `evidence/product-iteration-{808,811,812,813,820,895,941,1378,1380,1382}.json`,
`evidence/product-iteration-2627.json`, and
`runs/iteration2627-c482/combat_contract.json`; use the C482 review for
corrections and caveats. Pin full SHA-256 for the examined Client.dll,
GoldenLand.exe and Server.dll against the retained contract; use retained
mapped extracts first and check only missing branches and readers.

1. Follow `Client 0x120c80a4/0x120c7358 → host 0x40FEE4/0x415E88/0x4167FB
   → Server 0x140294A0`. Bind Client action/mode and target input, the
   host-selected source, target-key translation and selector 2 gates.
   Keep 941's synthetic transport separate. A positive LIFE check,
   occupied slot or a pointed-at entity alone is not legal attack
   admission; do not assume Client IDs equal Server keys.
2. Follow `0x14017AA4/0x1401D598 → 0x1401BBCC` through the actual callback,
   target-key write, action queue/reader and selected animation resource
   cue. Bind the mode, action ID, selector, resource lookup and cue equality
   for that same action. Distinguish the dialogue/non-damage path and verify
   the dispatch receiver/table for any indirect edge; a stored callback
   pointer (1382) alone is not its execution.
3. Join the producer's target, mode and event mask to `0x14055C58`; follow
   the corrected calculator receiver's mask/row selector and the source
   `+0x109c → DAT_14088DF8` lookup to the actual row and selected branch.
   Separate the action/cue resource lookup from the calculator row unless
   the bytes establish a join. 1380's occupied row3/type21 is a source
   baseline, not a row selected for an ordinary attack; a default string or
   branch is not selection proof. Use `0x1401CCAC` only for the existing
   direct event join if reached; no new arithmetic/consumer census.

## Acceptance and reporting

Deliver one concise ordered chain. For each confirmed link record
caller/callee, callsite or branch VA, selection predicate, input origin
(actor/config/row key), and binary hash or pointer to its full pin;
identify the concrete action/resource row and calculator branch by
lookup key and consuming VA if bound. Label statically proven conditional
paths, live actor/config dependencies, and synthetic transport separately.
Full static chain acceptance requires one joined legal target/action and
concrete row and calculator branch; no live observation is needed to
describe a statically established condition, and none may be claimed.

If a value or indirect edge cannot be bound, report partial: confirmed
prefix, first undecidable predicate/key, remaining alternatives and the
smallest future observation that separates them. Specify the exact setup
(retained source and legal target if evidenced, otherwise name that unmet
prerequisite), one ordinary action, and the same-instance callsite/row/
branch observation that differs between alternatives. Request only the
fields needed for that distinction; no live check, synthetic event or
assumed target/delta. Review and close/report after the one start. No
gameplay, native/captured/admitted parity or optimization claim.

Read-only static only. No game/runtime, input, debugger, product/admission
edits, target hunting, broad combat census, RL_24, P55, Diary, or `/loop`
resumption through this plan. Keep protected inputs immutable. No user
prerequisite; `UA-C023-ATTACH` stays optional. Latest review:
`reviews/review-RE-C483.md`.
