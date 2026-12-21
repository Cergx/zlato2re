<!-- re-plan {"cycle_id":"RE-C628","revision":1,"status":"active","type":"investigation+conditional fix: native-comparison walking at the L1_3 west exit (bind native feet walkability and the cursor activation domain for trigger_11/tg_exit_L1_2.scr offline-first with pre-registered rivals, then one discriminating native session on the fresh-start route), fix the ordinary exit walk only on the bound native rule","global_milestone":"G2","baseline_iteration":2851,"review_baseline":2851,"N":6,"latest_review":"reviews/review-RE-C627.md","cycle_hard_max":10,"next_iteration":2852,"review_by_iteration":2858,"review_by_exclusive":true,"review_due_after_iteration":2857,"planned_game_sessions":1,"game_sessions_max":2} -->
# RE-C628 r1/G2 - Native-comparison walking at the L1_3 west exit: bind native feet walkability and cursor activation for trigger_11, then fix the ordinary exit walk only on the bound rule

[Review C627](reviews/review-RE-C627.md) · [C627 closure](reviews/archive/RE-C627/closure.json) · [C627 r1 final plan](reviews/archive/RE-C627/task-plan-r1.md) · [C627 r1 reports](reviews/archive/RE-C627/iteration-reports.md) · [Node-children evidence](evidence/rl5-c627-node-children-mask-20261221.json) · [Script-param evidence](evidence/rl5-c627-script-param-mask-20261221.json) · [Runtime-mask evidence](evidence/rl5-c627-runtime-mask-zero-20261221.json) · [Exit-goal tests](tests/test_exit_goal.py) · [Board trigger_11 row](docs/RE_TASKS.md)

**Predecessor closed honestly on a different gap.** RE-C627
closed PARTIAL at three starts (2849-2851, all partial; the
remaining three interval starts and the rest of the ceiling
— seven starts — surrendered): it was the final attempt on
the sheet capacity x1.1 branch. Offline, the mask filler
was bound to a CScript node's children (2849; the C626
item-record reading corrected in place) and a full
scripts.pak scan (35,356 tag-48 call nodes) found no call
passing mask 0x2000 — with the settings gate off the setter
ORs the raw person-parameter index and cannot produce
bit 13 (2850). The pre-registered runtime join then fired
its stop branch: with the sheet open on crafted-dword7,
mask-table elements 0-3 and the first participant's +0xf8
bit 0x2000 stayed zero across 618 samples at 0.1 s while
the sheet showed capacity 44.0 and AP 32/36 (2851). The
traced script mask path is refuted as the source; a
sub-0.1 s transient fill is unexcluded in principle but was
never seen. No port-available input exists in any examined
route and no port change landed (port 40.0 vs native town
44.0). The branch is PARKED: no third successor on this
edge absent genuinely new positive evidence. The level-4
worn-effect divergence (port 27/38 vs native 20/32, never
mixed) stays the C619/C623 boundary.

## Outcome

The ordinary pedestrian transition L1_3 -> L1_2 through
trigger_11 (`tg_exit_L1_2.scr`) is bound natively — feet
walkability and the cursor activation domain both named by
a discriminating observation — and the port's ordinary exit
walk uses the bound rule at its implicated site with the
fresh-start consumer route green; or the native rule binds
but activation is unreachable from every reachable
position (or delivery fails after one retry), the edge is
parked as a named boundary with exit-select remaining the
verified port route, and this cycle closes PARTIAL.
Retained offline points to reproduce or refute: all 33
active mask points on the 12 px lattice are blocked for
the port's sprite-frame `Player.blocked` (mask ends at
x=69; the frame rule needs x>=73); the full reachable
search from the fresh entrance (3354,643) covers 2652
positions, none inside the mask frame's 480 px
neighbourhood, with 891 positions there passing the
footprint test; nearest reachable point (2670,1195), 103
ordinary CLI steps. Review on acceptance or boundary; in
any case after the sixth start (2857). Unused starts
surrendered. No radius expansion, no active-anchor
connection, no imported samples.

- **Offline geometry first (no load; at most two starts).**
  Re-derive the reachable set, mask frame and
  `native_trigger_domain` from the packaged L1_3 mask
  (`travel.native_trigger_domain`,
  `scene_render.Player.blocked`, the retained board
  geometry), and write the predicted native read BEFORE
  any load, per rival: (a) feet walkability — the native
  actor on foot enters the activation domain, so the
  port's sprite-frame rule is wrong at its implicated
  site; (b) sprite-frame stop — the native actor also
  stops at the frame boundary and the transition fires
  only by cursor activation on the mask from the nearest
  reachable position; (c) cursor-only domain — activation
  depends on the cursor mask point, not on feet reach.
  Each rival predicts the furthest native actor position
  and the activation outcome on the staged read; rivals
  must differ observably, or the staged read is redesigned
  offline before any session is spent.
- **The discriminating native session (one start; a second
  only if the first is a delivery failure, never a third).**
  Fresh L1_3 in the disposable work runtime (slot0 staging
  only there and under `runs/<id>/`): drive the actor by
  ground clicks toward the west arch/corridor (the
  office->arch->corridor route was partially driven in the
  earlier Gryn first-entry work; west-arch clicks there at
  (70,605)/(45,600)/(120,575) were unconfirmed and are not
  evidence). Record the native actor projection at the
  west end, then cursor hover/click activation attempts on
  the mask points, with a LoadArea positive control (area /
  owner-registry change proving arrival at L1_2_e_L1_3).
  The read must discriminate rivals (a)/(b)/(c) as
  pre-registered; a delivery failure (route not driven,
  activation outcome unreadable) earns the one retry, a
  completed negative does not.
- **Conditional fix only on the bound native rule.** Apply
  the bound feet/activation rule at its implicated site
  (`Player.blocked` footprint,
  `travel.native_trigger_domain`, or the `walk_exit_plan`
  approach rule in `replay/placed_terminal.py`) so the
  ordinary exit walk — not exit-select — uses the bound
  domain; pin `test_exit_goal`, `test_exit_point` and the
  placed-terminal fresh L1_3 -> L1_2 consumer route
  (entering L1_2 at L1_2_e_L1_3; Kotar reward/quest state
  unchanged unless the dialogue was completed on the
  route). If the native rule matches the current port
  rules, replace the unbound approach-ring assumption with
  the native-bound domain pin. If feet walkability binds
  but activation is unreachable from every reachable
  position: no port change beyond naming the boundary,
  close PARTIAL, park this edge. Runtime mask / adoption
  of the exit as an active anchor, widened activation
  radius, and imported occupancy samples are out of scope.
- **Spare starts** only for consumer acceptance of a landed
  fix, or the one delivery-failure retry of the native
  session; otherwise surrendered.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. Runtime scope derives afresh from AGENTS.md and
   the live STATE mode under standing authorization (native
   dynamic authorized in the current mode; the metadata
   estimate is not the authorization). Executable runtime
   only `runtime/disposable/work`; staged saves only there
   and under `runs/<id>/`.
2. Offline geometry and pre-registered rival predictions
   before the native session; the discriminating session;
   conditional fix and consumer acceptance in the same
   outcome when bound.
3. Early review on acceptance or boundary. A completed
   negative on activation is a boundary outcome, not a
   reason for a third native session or a radius widening.

## Verification and limits

`python tests/test_exit_goal.py`,
`python tests/test_exit_point.py`, the placed-terminal
fresh L1_3 -> L1_2 walk consumer route if the fix lands;
plus `python tools/validate_evidence.py` and workflow
status. A gated-Tk skip is not coverage.

Native reads are captured observations for the staged
fresh-L1_3 context only. The earlier west-arch clicks from
the Gryn first-entry work are unconfirmed attempts, not
evidence for or against any rival. Movement on other edges
(Journey calculated walks, RL_5 ground movement) is not
re-opened by a result here; whether a bound feet rule
transfers beyond this trigger is a named limit. G2 remains
PARTIAL after this cycle in every outcome; G3 remains
PARTIAL with the capacity branch parked. RL_24/P55/Diary
(C8) and the retaliation route stay parked. Withdraw root
and children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## Accounting

Cycle baseline **2851** (RE-C627 closed PARTIAL at three
starts, seven ceiling starts surrendered). Review baseline
**2851** (factual STATE high-water covered by the C627 r1
review). N = **6**, the workflow default min(6, 10 minus
all cycle starts). First possible start **2852**; review
due when the sixth start above 2851 is consumed (2857) or
earlier on acceptance/boundary.

## Close rule

At review this cycle closes honestly: COMPLETED only if
feet walkability and the cursor activation domain are
bound natively AND the ordinary (non-exit-select) exit
walk from the fresh entrance is reproduced in the port
consumer under the bound rule with tests green. PARTIAL if
the rule binds but activation is unreachable from every
reachable position, if delivery fails after the one retry,
or if rivals stay tied. In the PARTIAL case this edge is
parked (exit-select remains the verified port route) and
the next successor must select a different gap. No third
native session on this edge, no radius expansion, no
level/constant fits.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
