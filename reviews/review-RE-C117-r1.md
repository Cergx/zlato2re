# RE-C117 r1 review — reputation closed, tag-15 sense recovered; revise to one evaluator edge

Decision: `revise_approach`; `cycle_id` `RE-C117`; `cycle_closed:false`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1524–1526 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1523, new
review baseline 1526, counted 3/10 (interval 3/3: r1 1524–1526). Seven
ceiling starts remain. Next interval 0/3, next 1527, review by 1529
(then 6/10). No cycle close, no REPORTS reset, no reporter.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by
reviewer. REPORTS markers carry the three body_sha256/started_utc values
consistent with the assignment facts — no provenance variance to
reconcile. `reporting:null`: no pending reporting gate.

## What the interval actually did (versus the r1 plan)

1. r1 planned ONE packaged trigger reference to 886/892 decoded to trigger
   semantics against the visible dialogue path. That did not happen: no
   `scripts.pak` reference decoded, no level-object scan, no trigger
   record, and no anchor-scoped blocker recorded. r1 acceptance is unmet —
   the route was deferred by discovery drift, not refuted.
2. 1524 SUPPORTED graph census plus reputation closure. Tier-A RL_5 graph,
   1,311 nodes, exact closure; tags 49×298 through 15×3 (nodes 541/1027/
   1165). Node 1027 takes operand 1028 = tag 23 `slava`; BT_VARS holds
   `slava` 47.0/28.0/14.0/3.0/0.0 while the hero sheet holds 51 in a
   separate field. No `51 → 47` transform exists — this supersedes the
   C106–C114 and 1501/1505/1512 search. Caveat stands: exact value
   agreement over three captures plus the graph reference, no traced
   native label read.
3. 1525 SUPPORTED latency proof. In-process visited-set capture over the
   four supported pages (149/137/138/140 nodes) touches none of 541/1027/
   1165. The missing tag-15 branch is latent, and the gap fails loudly
   (`unsupported node tag 15`) — it cannot silently mistarget a page.
4. 1526 SUPPORTED PROVEN_STATIC semantics. Client.dll ladder
   `0x1201BC7F`–`0x1201BCFD` dispatches `cmp ebx,<tag>; je` onto paired
   handlers (0xE/0xF → `0x1201C322`, 0x16/0x17 → `0x1201C259`, and the
   0x10/0x11, 0x12/0x13, 0x14/0x15 pairs). Tag 15 returns 1 when the first
   operand is strictly less (`cmp edi,eax; jge` skips the return), so
   tag 15 = `a < b` and paired tag 14 = `a > b`. Tags 10/11 use a
   different operand evaluator (`0x1201ECD8`); tag 11 returns 1 when its
   first operand is greater. The port's 11→`<` / 10→`>` mapping is flagged
   as a possible operand-order reversal — recorded, not a claimed bug:
   its pages match the observed native pages 886/899/4394. The evaluator
   was not modified.
5. Bounds kept: static and in-process port reads only; zero product files
   changed across the interval; suite 699 OK standing.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: census → latency → sense is one dependent chain, each
  start consuming the prior start's producer.
- Method note: the interval drifted off the written r1 route (graph/tag
  work instead of the trigger reference) without an early-review request.
  The producers are real and stand, but r2 re-anchors the plan to the
  discovered edge rather than pretending the trigger route executed.
- Captured/admitted/PORT_ONLY labels unchanged. No user-only blocker, no
  new approval gate. LOOP not stale.

## Why revise rather than extend or close

Why not extend: r1's method (one fired `scripts.pak` trigger reference)
has zero executed steps and no recorded blocker; extending the same method
ignores the interval's delivered producers and leaves the recovered tag-15
sense unexploited while the loud-failing gap persists.
Why not close: the tag-15 story is one unfinished dependent edge (sense
recovered → order unverified → unimplemented) inside a cycle with seven
starts left; closing PARTIAL now and reopening the identical edge as a new
cycle is cycle-per-edge fragmentation. The r1 trigger outcome is deferred,
not completed — reported honestly as unmet, with the route carried as
fallback rather than silently dropped.
Decision: same cycle, revised target — ONE tag-15 evaluator edge
(operand-order verification, then bounded 14/15 implementation with an
observing regression), N=3.

## Next slice (r2)

r2/G2/N3, original baseline 1523, review baseline 1526, intervals
1527–1529: levers (a)+(b) as one edge — first verify the tag-10/11
operand order statically (client child-operand order at
`0x1201C2D9`/`0x1201ECD8` versus the port's left/right link order;
consistent → confirm, reversed → correct with a regression), then
implement tags 14/15 per the recovered sense with an observing regression
that fails before on `unsupported node tag 15` and passes after, effect
limited to nodes 541/1027/1165, with pages 886/899/4394 unchanged.
Fallback: the exact anchor-scoped blocker closes partial. The r1 trigger
route stays deferred fallback only. Lever (c), the playable-path campaign,
is explicitly not this interval.

## Handoff

Superseded r1 plan BEFORE replacement:
`reviews/archive/RE-C117/task-plan-r1.md`. Pre-revision reports BEFORE
metadata edit: `reviews/archive/RE-C117/iteration-reports-before-r2.md`.
Same-cycle disposition (cycle_closed:false):
`reviews/archive/RE-C117/revision1-closure.json`. Recovery:
`reviews/transitions/RE-C117-r1-to-r2.pre-revision.json`. Ready REVISION
receipt LAST: `reviews/transitions/RE-C117-r1-to-r2.json`. No reporter for
this in-cycle revision.

Default verifies authentic completed bridge/actual agent_id, runs
verify-revision, aligns sole STATE/NEXT at 1526 (RE-C117 r2/G2/N3 at 3/10:
1524 census plus reputation closure, 1525 latency proof, 1526 PROVEN_STATIC
tag-15 sense with the 10/11 order flag; zero product change; suite 699 OK;
r1 trigger acceptance unmet, route deferred; successor r2/G2/N3 tag-15
edge, review baseline 1526, interval 0/3, next 1527/by 1529), preserves
1524–1526 canonical COMPLETED bodies, Iteration1411/history/lessons and all
accounting, then revises to r2. No REPORTS reset, no cycle activation, no
reporter. Reviewer does not edit STATE/status/RESULTS_RU/product/evidence,
dispatch, activate, stage or commit.
