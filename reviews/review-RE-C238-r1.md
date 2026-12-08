# RE-C238 r1 review — extend_budget; opening-vs-first-reply persistence edge plus the port timing consequence

## Decision

**extend_budget; acceptance_met:false; cycle_closed:false; project_complete:false.**
Same cycle ID RE-C238, baseline2004 preserved; all three r1 starts
(2005–2007) and canonical reports preserved byte-verbatim. Successor:
r2/G1/N2, baseline2004/review2007, cycle3/10, next2008, review
by2009/before2010; seven ceiling starts unused. No report reset, no
reporter, no cycle rename, no closed-cycle activation.

The outcome is unchanged: bind the native farewell-close persistence
join or close it, via the same method (pre/post-save captures under
the away gate, read-only diff through existing BT_* decoders, one
observed port consequence). Only the interval budget extends: r1 spent
N3 reaching a terminal measured lead, and r2 finishes exactly that
lead — one generation1/opening save to pinpoint the persistence edge,
then the port timing consequence.

## Why r2, not a close

r1 interval N3 is spent (2005–2007, 3/10). Acceptance: criterion1
partial (three owned-process runs exist with provenance/cleanup, but
only 2006 captured a valid pre/post pair and its post header is
invalid mid-write); criterion2 partial (the close-side delta is bound
as ABSENT, but the opening-vs-first-reply edge is unmeasured);
criterion3 unmet (no port consequence, no product). That would normally
close PARTIAL — except 2007 is not a repeated equivalent failure: it
is a terminal measured lead with an explicit named follow-up that was
never attempted. 2005 proved the post-close F5 save is real
(159,305 bytes, `Игра сохранена`); 2006 proved the reward predates the
close (pre159,522 valid + post159,586 mid-write, both bracelet
kind25/ref1019/1 and MainQuest1, close delta ABSENT); 2007 proved the
reward predates the reply1 branch (Page12711 gen2 and Page15151 gen3
saves both 159,522 bytes with identical wallet/quest, branch+close add
no delta). Each start narrowed the edge by one page; the opening-vs-
first-reply save at generation1 is the same proven probe moved one
page earlier, not a new method or a retry. Closing now would strand a
three-step narrowing run one save short of its edge plus the already-
identified port consequence (C235 close-commit is late). The textbook
case for `extend_budget`: same outcome, same method, one finite step.

## Real behavior and limits

Real: the native Kotar reward (wallet bracelet kind25/ref1019/1,
`L1_Svetlograd_s1_MainQuest=1`, `ZLATO_state=1`) persists at or before
Page12711 — 2007's two same-process native saves (PID16040) decode
identically, and 2006's pre/post pair (PID9136) already showed the
close adds no decoded owner/quest delta. The port's C235 consequence
(committing Hero bracelet + MainQuest + 2 road requests on the
authored close) is therefore later than native persistence: a real,
named timing mismatch, not a guess. Three owned-process native runs
(PID3816/9136/16040) all completed with disposable reset true and no
owned process left; no debugger attach, no text scan, no heap-anchor
reuse, no panel chase at any point.

Not real: no opening-vs-first-reply edge — the generation1 save was
never captured, so "at opening" vs "on first reply" is unresolved. No
valid post-close save (2006 post header invalid mid-write; 2007 post
missed by cleanup), so the close-side world-byte diff
(4017 differing bytes outside decoded fields) is uncharacterized. No
port consequence; no product, test, or canonical change in any of the
three starts. All work PORT_ONLY; optimization UNMEASURED.

Falsification ledger: (1) native reward persistence edge — narrowed
to opening-vs-first-reply, gen1 save named; (2) close-side world-byte
diff — open, needs a stable post-close copy; (3) port close-commit
timing — falsified as late vs native, consequence pending.

Repeat note: 2005/2006/2007 are a narrowing sequence, not equivalent
failures; each changed the probe page and each bound a new ABSENT.
The mid-write copy (2006) and missed post snapshot (2007) are
sequencing defects already diagnosed: F5 then wait for write-stable,
copy before menu cleanup.

## Selected r2 target: gen1 save, then the timing consequence

Unknown to resolve: whether the reward persists at dialogue opening
or on the first reply (generation1 save through existing decoders),
and the one observed port-side consequence of the bound timing — the
C235 close-commit must move earlier or be proven equivalent, with
affected-scope tests.

Method (finite, same as r1): one owned-process native run under the
away gate reproducing the 2007 route; F5 + write-stable copy at the
opening/generation1 state, then the existing Page12711/Page15151
saves as controls; read-only diff through existing BT_* decoders. Then
one minimal port timing change with a live consumer observation and
exact count/time tests; full terminal file only for a red
contract/regression. ABSENT stays ABSENT; no invented record.

Stop conditions: r2 closes honestly PARTIAL on the edge binding plus
one observed port consequence, or PARTIAL/BLOCKED on a documented
ABSENT; a second extension for another edge is forbidden. At cycle10
only honest closure is allowed.

Out of scope: new save schema; debugger attach/INT3 (C229 block
stands); memory text scans (C231 scan phase closed); heap-address
reuse (1990 refuted it); any post-close world/panel input chase (C237
closed it); retrospective C211/C212/C222/C226/C229–C237 acceptance; no
proof-only interval or count/pin-only finalizer.

## Verification budget and framing (binding for r2)

Assert changed behavior plus its intended consumer only: the edge
binding (or documented ABSENT) and the one port consequence, with
affected-scope tests (exact count/time). Reuse without re-deriving:
C232–C235 close route and Server probe, 2005 F5-save proof, 2006
pre/post pair + close-delta ABSENT, 2007 Page12711/Page15151 pair +
branch-delta ABSENT, existing BT_* decoders, C235 port bindings.

## Parent application and STATE alignment

Verify bridge exact role/definition identity/success/actual
usage/nonempty final result; then verify-revision, align compact
sole factual NEXT and revise NOT activate. Preserve
Iteration2007/history/lessons/ALL2005–2007 accounting; zero ceiling
starts dropped. NEXT: RE-C238 r2/G1/N2 opening-vs-first-reply edge
plus port timing consequence, baseline2004/review2007,
cycle3/10, next2008, review by2009/before2010; same method, no
second extension; PORT_ONLY; optimization UNMEASURED. No reporter,
reset, close or rename. Dynamic envelope authorized; operator-away
gates; STOP/mode/owner/roles unchanged; only operator clears STOP.
No user-only blocker; UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled. Optimization UNMEASURED. Project incomplete.

## Paths

- Review: `reviews/review-RE-C238-r1.md`
- Archives: `reviews/archive/RE-C238/task-plan-r1.md`,
  `reviews/archive/RE-C238/iteration-reports-before-r2.md`,
  `reviews/archive/RE-C238/global-plan-before-r2.md`,
  `reviews/archive/RE-C238/user-actions-before-r2.md` (all byte-verbatim)
- Disposition: `reviews/archive/RE-C238/revision1-closure.json`
  (`cycle_closed:false`)
- Recovery: `reviews/transitions/RE-C238-r1-to-r2.pre-revision.json`
- Receipt LAST: `reviews/transitions/RE-C238-r1-to-r2.json`
