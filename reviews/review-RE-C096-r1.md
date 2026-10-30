# RE-C096 r1 review — revise the same approach

Decision: `revise_approach`; `acceptance_met:false`; `cycle_closed:false`;
`project_complete:false`. Keep the terminal restart outcome and ALL FIVE original
acceptance groups. R2/G2/N3, original baseline1430, new review baseline1432;
preserve COMPLETED starts1431/1432 (2/10), next1433, review by1435.

## Accounting and scope

This is an early achieved-outcome request at interval2/3, NOT an exhausted N3
checkpoint. The assignment/status prose saying the interval was spent is wrong;
the two durable starts and two canonical completed reports are authoritative.
No failed/interrupted/research-only/unfinished iteration IDs. Harness repairs are
not extra starts. Archive r1 and all pre-edit reports verbatim; do not reset them,
close/rename the cycle, activate a successor or dispatch a closed-cycle reporter.

Reviewed source, retained stdout, acceptance script/result and product evidence
1431/1432. `python tools/re_workflow.py status` returned `review_pending`.
No product/game/debugger/tests/builds were executed by this reviewer. Reports of
31/32 passing focused tests are parent evidence, not reviewer reruns.

## Original acceptance crosswalk

1. **Substantially supported, identity join incomplete.**
   `runs/iteration1432-c096-connected-restart/route.stdout.txt:1-31,75-95,131-151`
   exposes help/restart/PORT_ONLY, initial page886/current offered6645+4391,
   missing order AND flag, admitted one-member roster and fresh overrides.
   Startup and both restart inspection movement dictionaries agree, including
   reset driver clock0. Delivery/presentation each show active generation1 with
   mirror/cache1, not a monotonically advancing restart generation. The separate
   fresh child is joined only for movement/policy in `acceptance.py:176-186`;
   current page/offered payload, roster/overrides and fresh-vs-retired mutable
   identities are not independently joined there. Retain visible success; finish
   the original full-state join without inventing a new generation requirement.
2. **Partial.** Same real child visibly executes order→Save→restart→removal→
   settled walk[57,69]→restart→order→Load→quit, exit0/empty stderr. Two restart/play
   transitions work; no `talk` command occurs anywhere in `ROUTE_STDIN`.
   Post-walk current-camera talk/reunion and no duplicate/stale re-entry remain
   unexercised. `acceptance.py:161-170` compares final policy/overrides/roster to
   pre-Save inspection, not a strict-reader document; no movement join to that
   document is performed. More importantly, the pre-Load branch is ALREADY the
   saved code1/roster/overrides/movement branch (`route.stdout:170-194`). Thus
   those equalities cannot distinguish ordinary Load from a no-op. The conditional
   `page_keys[-1] == page_keys[2] if ... else True` does not close this gap.
3. **Partial direct-API coverage.**
   `tests/test_zemfira_terminal.py:2122-2149` checks snapshots for active-page,
   malformed and unsettled refusal, but unsettled state is set by assigning
   `movement.moving=True`, not the public mover command claimed in report1431.
   It checks neither configured file bytes nor explicit absence. These are direct
   `_restart_session` calls, not delivered ordinary stdin commands. Keep the
   supported refusal observations; observe the original file/absence invariants
   and label the direct unsettled probe truthfully.
4. **Intermediate API regression only; consumer criterion unmet.**
   `tests/test_zemfira_terminal.py:2152-2194` patches the actual shared fresh
   candidate callable, checks full snapshot plus mover/delivery/presentation
   identity and checkpoint absence, restores the exact callable, then retries
   `_restart_session` successfully. Useful atomicity regression, not a real child
   receiving the SAME ordinary command through its dispatcher. The connected
   child contains no fault/refusal arm. Keep one real preparation edge, not a new
   source-refusal matrix; carry its observer into the ordinary child.
5. **Unmet preservation/provenance claim; clean exits supported.**
   `acceptance.py:94` waits for the whole child to exit BEFORE `:116-120` reads
   the alleged post-Save baseline. `:173` rereads that same already-final file.
   This is a final-file self-comparison, not a baseline immediately after Save
   retained through restarts/Load/exit. The final1208-byte SHA256 is genuinely
   `d2b9928e37037b31d3a582b9d1d9d86f665615af3c9cc685a0a7d34b55691fe7`;
   timing/preservation are not established by it. The EOF arm sends only
   `inspect`, never restart. Child PID is literal `child-route`, not an OS PID;
   fresh/EOF child records and complete stream retention are missing. No finite
   execution pre/post source/config/consumed-input pins or observer identity are
   recorded. `no_gui_markers` merely searches stdout for `tkinter`; it is not
   observation of imports/process/audio startup. Product/source declarations say
   foreground-free, but the original execution assertion still needs evidence.

## Implementation contract gaps

`replay/zemfira_terminal.py:380-410` assigns new movement/delivery/presentation,
page/fields and clock on LIVE `self`, then calls fallible `_enter`; exceptions
restore stashed state. This is the rollback design expressly excluded by r1's
private-complete-candidate-before-publication contract. The comments describing
private preparation do not match these assignments. No observed external partial
publication or newly reproduced crash is alleged. Repair the local restart
preparation boundary, reusing `_enter` validation without a copied implementation;
prove the existing one edge against the complete preparation before publication.

The terminal also opens `persons.pak`/CONTROLLED_ACTOR_BINDING solely to call the
viewer producer, whose `_prepare_rl5_entity_presentation` result is discarded
(`input_play.py:5228-5286`). R1 explicitly excluded required person-art/GUI
presentation for the CLI. Reuse/factor the data-only fresh producer and migrate
its affected callers cleanly; preserve existing viewer behavior. Do not turn this
into a new visual campaign or source-refusal matrix.

The1432 fresh-field commit/driver-clock repairs are useful product changes.
Historical1431 claims are preserved, not silently rewritten as final-code proof.

## Executable r2 direction

One connected source/caller repair→ordinary CLI acceptance milestone. Prepare
complete data/page/lifecycle privately, remove the unused entity-art dependency,
then drive one staged stdin/stdout child with the existing configured producers:
nondefault authored progress→Save→capture bytes BEFORE sending restart→two
restart/play transitions including settled walk/current-camera talk→a genuinely
DIFFERENT live branch→ordinary Load joined to the strict-reader saved document→
quit. A changed camera/position/order/roster must make the Load join discriminating;
use existing supported commands, never private branch seeding. Observe existing
refusals and ONE exact-callable preparation failure/retry through the same child;
public mover API direct probe is allowed for unsettled input. Add an absent-file
restart→EOF arm. Record real PIDs, streams, finite execution pins and exact
observer identity. Reuse the existing ordinary-loop envelope conventions.

Default may repair local route/observer methods in-plan. Acceptance proof belongs
with the repair; no unchanged-product suite-only/visual-only iteration or added
checker floor. Tests must observe plausible behavior, not echo wiring/wording.
Required helper/unit coverage alone never substitutes for ordinary consumption.

## Operational assessment and limits

Two starts produced a useful foreground-free action; this is not the prior
unchanged-product verification fragmentation. The recurring bottleneck is
checker plausibility: a post-exit baseline is labelled post-Save, symbolic PID
is labelled child identity, and a nondiscriminating Load join is labelled restore.
Resolve those together, not one new cycle/start per missing edge. No measured
optimization: four seconds has no matched baseline; UNMEASURED. No new gameplay
subsystem/native New Game/AI/follow/combat/world/save parity is accepted.
CAPTURED/ADMITTED/CALCULATED/PORT_ONLY limits and G2/G5/G6/project incompleteness
remain. C095/C094/C093 verdicts and all parked boundaries are unchanged.

No user-only blocker, new authorization gate, primary/driver/role mapping change
or LOOP policy edit. UA-C023-ATTACH stays optional/dormant; UA-OMO-VERSION remains
fulfilled. Only operator clears STOP; common live mode/owner/input/protected-root
gates remain. C089 clearance is not perpetual.

## Parent handoff

Archive/disposition: `reviews/archive/RE-C096/`.
Recovery: `reviews/transitions/RE-C096-r1-to-r2.pre-revision.json`.
Ready revision receipt LAST: `reviews/transitions/RE-C096-r1-to-r2.json`.
Parent verifies actual specialist bridge, binds real agent_id, verifies revision,
aligns sole STATE/NEXT at1432 (r2, baseline1430/review1432,2/10,interval0/3,
next1433/review≤1435), then applies `revise`. Preserve both canonical completed
reports, Iteration1411/history/136 lessons and all earlier accounting. Add a
factual qualification of the old full-acceptance/baseline claims without editing
the canonical report bodies. No activate/reset/reporter. Reviewer does not edit
STATE/status/RESULTS_RU, implementation, tests or evidence and does not commit.
