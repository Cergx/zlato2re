# RE-C221 r2 review — real single-step block still escapes go

## Decision

**revise_approach; acceptance_met:false; cycle_closed:false; project_complete:false.**
Same C221 outcome, r3/G2/N2, baseline1967/review1969. TWO COMPLETED starts1968–1969
remain consumed at2/10; eight ceiling starts remain. Permit1970–1971, review by1971
before1972, early on achieved outcome/materially invalidated route. This is a
concrete unfixed product defect, not a proof-only extension or two-start quota.
No cycle rename, report reset, reporter or closed-cycle activation. Pending reason
says “at1970”; actual factual high-water is1969 and r2 used1/2 interval starts.

## Concrete criterion1 failure

`replay/placed_terminal.py:1183` calls `walk_run(dx,dy,chunk)`. For chunk1,
1261–1262 still delegates to `walk_step`; the real `Player.step` returns an empty
list when blocked (`scene_render.py:247–257`), and walk_step1246–1249 raises
PlacedSessionRefused. Consequently `before == after` at1187 NEVER executes for
that real failure. If an earlier planned leg/chunk moved, the exception escapes
go and the CLI1747–1748 falsely prints “state unchanged.” No rollback occurs.
This is the SAME named r1 product defect, not a newly expanded acceptance demand.
Source control flow proves the contradiction; reviewer did not run a product
reproduction or establish a natural current-corpus unexpected block.

The new test348–370 mocks BOTH walk_plan and walk_run. Its blocked stub RETURNS
“Walker: unchanged” rather than executing the real raising path, and has no
previous moving leg. It cannot catch this defect. Its long-run case changes XY
inside a stub and checks forwarded chunk counts, not real planner/Player movement.
No detour-stop regression or retained real execution-edge stop control exists in
the reviewed run. Replace this forwarding/mock test during the fix; do not count
its green result as movement proof.

Chunking to256 is present. Per-chunk Manhattan deltas now sum across cardinal
legs and avoid the old whole-route cancellation, provided real step movement is
used. However go still parses `stopped=blocked` from display text and never checks
actual final XY against the planned endpoint before printing Arrived. r2 explicitly
required structured execution, actual step count and endpoint confirmation; retain
those requirements while fixing the exception, not a new architecture campaign.

## Actual behavior / original acceptance

1. **PARTIAL.** Shared bounded planner and normal product movement work at acquired
   endpoints. Long-run chunking source change is present; real count1 obstruction
   still escapes, mock-only edge coverage is insufficient, final endpoint is not
   explicitly confirmed. No native navigation/collision/AI claim.
2. **SUPPORTED at exercised PORT_ONLY scope.** Main PID29256/36 discovers actual
   displayed speaker IDs, executes go rather than harness walk, reaches commander
   2448,1125/4steps, earns reward, consumes displayed exact l10_2 exit, reaches P543
   1824,2493/126steps, transfers to public995/sword1/recipient5, returns via displayed
   exit and reaches commander2592,1074/47steps, executes offered7628. Restart then
   go/open and actual offered7629 yields fresh Page8390. This fixes r1's omitted
   fresh choice. Zero/unknown/bare-go/open-page cases are acquired.
3. **PARTIAL.** Fault PID13224/3 calls real level_inhabitants (17 rows), restores
   exact callable before raise, then receives the identical go immediately next
   and arrives. Refusal preserves recorded state/files. Prelaunch declaration
   still has only action/iteration/level/start/pins, not the promised independently
   complete mutable-field/file/identity declaration.27-key model lacks Player
   identity, full owner world/RNG, origin and complete session/evaluation inputs.
   Retained verifier checks only selected go model changes, skips bare go via
   startswith('go '), ignores successful-go receivers/sources/files, matches repeated
   commands to first spans, and indexes/nests before full typed/successor guards.
   It does not join manifest decoded raw text to physical bytes. No blanket proof.

## Independent read-only verification

No product/game/desktop/tests/builds/research/agents launched. Read stored10/10,
allTHREE controls' actual failure lists, and200-test OK/579.306s log, not rerun.
All39 physical UTF8 spans join actual command bytes, output bytes/hashes and decoded
text;37 adjacent state joins hold. AllEIGHT read pairs, THREE main refusals plus
ONE fault refusal equal the recorded27-key model/receivers/sources/files. AllSIX
successful go pairs including zero change only recorded walker XY/blocked/status;
actual endpoint text equals observed XY. All78 before/after maps contain exact ten
configured save paths;39 current unique pins match both processes' pre/post maps.
Six ordinal choices join the immediately offered reply keys, including fresh7629.

Controls genuinely name endpoint, non-XY preservation and removed actual-go-boundary
predicates, with no other recorded failures. They are artifact witnesses, not
product mutations/blocked execution. Wrong endpoint changes decoded manifest raw,
not binary stdout. Observer/driver are pinned; verifier/controls are not.
Manifest cycle/iteration still incorrectly say C218/1961. Evidence1969 still says
PENDING_TESTS/tests pending and recorded_utc2026-11-13 despite the completed log
and current review date2026-11-12. Parent records factual corrections under evidence
ownership without rewriting original reports/raw bytes or inventing insertion time.
Audit: `reviews/archive/RE-C221/reviewer-verification-r2.json`.

## Executable correction and limits

Use one boring counted real-Player execution path for go, preserving ordinary
walk's public1..256/refusal behavior. A blocked step returns a truthful go stop
with actual XY/count even after earlier movement; no false unchanged/arrival,
rollback, hidden open or widened reach. Do not infer execution from display text.
Confirm actual final XY before full arrival. Replace the mock forwarding test with
isolated real planner/Player coverage: >256 straight run; blocked single-step after
an earlier moving leg; detour stop whose travelled steps exceed net displacement.
Synthetic bounded scene/placement inputs and a labelled one-shot execution-block
control after real planning are acceptable; no fake plan, fake walk_run or injected
XY/owner. Restore the controlled dependency. These are PORT_ONLY controls, not
natural/native obstruction evidence. Exercise ordinary CLI exception wording/state.

Group the fix with ONE fresh intended-consumer route retaining commander reward,
P543 paired transfer, return and Restart/fresh offered choice plus original
planning-source immediate retry. Prepare feasible original declarations before
launch. Check only changed foreground-free behavior; no unrelated broad suite or
new dormant fault campaign. Local harness/query repairs remain default's scope.
Once the concrete product defect is fixed, any remaining original envelope gaps
mean honest PARTIAL closure, not another proof-only interval or renamed finalizer.

Repeated r1/r2 blocked-step claims without the real path are an operational
bottleneck: the exception is still visible beside the new before/after branch.
Inspect the real callee before designing its regression. Useful integrated play is
retained, not discarded; earlier partial cycles are not retrospectively accepted.
Optimization UNMEASURED; fewer inputs are usability, not a measured speedup.
No user-only blocker; UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Desktop terminally paused; STOP/mode/pause/owner/roles unchanged.

## Parent application / STATE alignment

Verify bridge exact role/definition identity/success/actual usage/nonempty result;
then verify-revision, align compact sole NEXT and revise NOT activate. Preserve
Iteration1969/history/lessons and ALL1968–1969 starts/report bodies. NEXT: C221 r3/
G2/N2, baseline1967/review1969,cycle2/10,next1970,review by1971; concrete real
count1 exception repair, plan/review pointer. Record criterion2 bounded supported,
1/3 PARTIAL,200-test log read versus stale evidence, and no natural stop acquired.
No reporter, reset, close or C222 selection. Strategist leaves STATE/status/
RESULTS_RU/LOOP/product/tests/evidence and existing canonical/control bytes untouched.
