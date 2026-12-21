# Review RE-C627 r1 - the runtime mask join breaks the traced chain (mask table zero while the sheet shows x1.1) and no examined route yields a port-available input - close RE-C627 PARTIAL (3 of 10 cycle starts used, 7 surrendered) and select RE-C628/G2 for native-comparison walking at the L1_3 west exit

**Verdict: ACCEPT 2849-2851 as executed and recorded within their
stated scopes, corrections included. Decide close_partial:
RE-C627 closes PARTIAL at revision 1 (3 unique starts
2849-2851, all partial; no failed, interrupted or unfinished
starts; the three remaining interval starts and the rest of
the ceiling — seven starts in all — are surrendered with the
cycle, not transferred). The cycle executes the plan's
pre-registered discriminating test and the `mask zero while
the sheet shows x1.1` branch fires: 618 samples at 0.1 s with
the sheet open on crafted-dword7 show mask-table elements
0-3 zero (mask and type) and the first participant's +0xf8
bit 0x2000 clear, while the same session's sheet frame shows
the x1.1 capacity 44.0 and AP 32/36 (2851). The traced script
mask path is therefore refuted as the source within the
sampled resolution, exactly the outcome the r1 plan
pre-registered as `stop, name the boundary, do not extend
the chain`, and the capacity branch closes as the plan's
named boundary: no port-available input exists in any route
examined this cycle or its predecessors (the packaged-script
scan finds no tag-48 call passing 0x2000; with the settings
gate OFF the setter ORs the raw person-parameter index and
cannot produce bit 13), the object carrying the flag was not
locatable through the world table (2844's 1670 samples in
C626, the 618 zero samples here), and no port change landed
(port 40.0 on crafted-dword7 vs native town 44.0). Extending
the remaining three interval starts was considered and
rejected: the only unexcluded rival is a sub-0.1 s transient
fill that was never seen in any sampling and that the code
read does not zero the table for, and even a transient would
still need a port-available input, of which none was found;
spending them on faster sampling or another static hop would
repeat the C621-C627 chain-extension pattern against the
plan's stop. Per the r1 close rule the capacity branch is
PARKED: no third successor on this edge absent genuinely new
positive evidence (a named script command/state proven to
reach the capacity object, or port-modelled state proven to
be that object's input). Successor RE-C628/G2 (N=6,
baseline/review baseline 2851) selects a different gap —
native-comparison walking at the L1_3 west exit
(trigger_11/tg_exit_L1_2.scr) on the fresh-start route. The
level-4 worn-effect divergence stays the C619/C623 boundary.
G3 stays PARTIAL. No user action required.**

This is the early review on the boundary the r1 plan names
as its final-attempt limit ("Review on acceptance or
boundary; in any case after the sixth start (2854)"), taken
after three starts because the boundary outcome is already
established and the remaining starts have no planned work
that could change the verdict.

## What is actually achieved (2849-2851)

- Node-children correction (2849, static): at 0x1403a153 the
  evaluator passes the CScript node itself as param_2 (and
  node+0x40 as the id) into FUN_14039888; FUN_14038fa8 walks
  node+0x18 children and a child with tag [child+0x3c]==0x16
  contributes [child+0x48] as the mask. The C626 "item
  records" reading of the +0x18 entries is corrected in
  place in two evidence files (CORRECTED markers; the
  archived C626 records stand, 2849 supersedes that reading
  by reference). Bit 0x2000 would be a script-supplied mask
  OR'd into the first active participant's +0xf8, not an
  item or stat field.
- Jump-table and corpus join (2850, offline): jump table
  0x14090580 maps tag 48 to the case at 0x1403a153. Over
  the packaged corpus (scripts.pak via cs_reader; population
  = 35356 tag-48 call nodes) the tag-22 children of tag-48
  calls carry [child+0x48] = person-parameter indexes
  (recorded histogram; index 13 resolves to INTELLIGENCE in
  the packaged graph l11.p522_desperados — the positive
  control that the scan reads the field it claims). With
  the settings gate OFF the setter ORs the raw index and
  cannot produce 0x2000; only gate ON plus index 13 could.
  The scan finds 0 tag-48 calls passing 0x2000; the literal
  8192 appears only as three plain tag-24 number nodes
  (l10.p556_healers_colleague.d556, l3.p617_silkmanufacturer.d617).
  The port already models person parameters, but the
  capacity object is not proven to be the participant, so
  no port change.
- Runtime join (2851, one native start, disposable work
  runtime, crafted-dword7, sheet held open; 618 samples at
  0.1 s; reset verified): mask-table elements 0-3 and their
  types (0x14089740 + 8*i, i=0..3) are zero in every sample,
  the first participant's +0xf8 bit 0x2000 is 0 in every
  sample (LIFE 63 identifies the participant row), and
  actor+0x1504 reads 38 throughout (pre-combat), while the
  same session's frame shows Вес 48.2/44 and AP 32/36. H1
  (script mask path is the source) is NOT OBSERVED; H2
  (join wrong object / other writer) is supported by this
  read; H3 (sub-0.1 s transient fill) is not excluded in
  principle — no fill was ever seen and the table is not
  zeroed by the code read — and is recorded as a limit, not
  a refuge. No port change: the branch input stays unbound
  and unreachable from port-available state in every route
  examined.

## Corrections and fragmentation assessment

- The C626 item-record reading is superseded by 2849's
  node-children binding (corrected in place in the two C626
  evidence files; archives unchanged). The C625
  combat-context and C626 level readings were already
  withdrawn/refuted in-cycle; nothing in 2849-2851 revives
  them.
- Fragmentation: this cycle is the third successive
  capacity-branch cycle (C625 named it, C626 separated its
  rivals, C627 ran the runtime join). Unlike the C626
  static hops, each C627 start changed the verdict space:
  correction → corpus refutation of the only arithmetical
  route → runtime refutation of the chain. The branch now
  stops at a named boundary under its own pre-registered
  rule, and the successor moves to a different gap (G2
  walking), so the pattern does not repeat.

## What is NOT established (labels)

- Native (captured observation, crafted-dword7 only, one
  session): sheet x1.1 (44.0, AP 32/36) contemporaneous with
  a zero mask table and clear participant bit (2851).
- PROVEN_STATIC (disassembly/Ghidra reads recorded in
  evidence): evaluator tag-48 case passes the node
  (0x1403a153); filler walks node+0x18 children, tag 0x16 ->
  [child+0x48] mask (2849); jump-table mapping tag 48 ->
  0x1403a153 (2850).
- Corpus scan (scripts.pak, cs_reader population above):
  0 tag-48 calls pass 0x2000; 8192 only as three tag-24
  literals; index-13 hits 126 among tag-48 children
  (population as recorded in the 2850 evidence).
- PORT_ONLY / unbound: no port-available input for the
  branch is identified; the port keeps the no-flag capacity
  (40.0 on crafted-dword7 vs native town 44.0, AP pool
  correspondingly lower). The capacity object's flag has no
  identified writer and the object itself was not located;
  a sub-0.1 s transient fill is unexcluded in principle and
  unobserved in fact.
- Unsupported: any rule fitting the branch by level, by
  save constant, by the sampled actor flag, or by a
  transient-script-fill hypothesis with no observed fill.
  The level-4 pair (port 27/38 vs native 20/32) remains the
  C619/C623 worn-effect divergence, never mixed with this
  branch.

## Successor RE-C628/G2 (baseline/review baseline 2851, N=6)

Native-comparison walking at the L1_3 west exit on the
fresh-start route, as the different gap the C627 close rule
requires. The ordinary pedestrian transition L1_3 ->
L1_2 through trigger_11 (`tg_exit_L1_2.scr`) is the one
spine edge the port reaches only by exit-select / a
PORT_ONLY approach rule: offline geometry recorded on the
board shows all 33 active mask points on the 12 px lattice
blocked for the port's sprite-frame `Player.blocked`
(mask ends at x=69, frame needs x>=73), no reachable
position from the entrance (3354,643) within the mask's
480 px neighbourhood (2652 reachable positions searched;
891 pass the footprint test in that neighbourhood; nearest
reachable (2670,1195)), and the board's named next step is
to bind native feet walkability and separately check the
cursor activation condition — neither connect the exit as
an active anchor nor widen the radius.

1. **Offline geometry first (no load; at most two starts).**
   Re-derive the reachable set, mask frame and
   `native_trigger_domain` from the packaged L1_3 mask
   (`travel.native_trigger_domain`, `scene_render.Player.blocked`),
   and write rival predictions before any load: (a) feet
   walkability — the native actor on foot enters the
   activation domain, so the port's sprite-frame rule is
   wrong at its implicated site; (b) sprite-frame stop —
   the native actor also stops at the frame boundary and
   the transition fires only by cursor activation on the
   mask from the nearest reachable position; (c) cursor-only
   domain — activation depends on the cursor mask point,
   not on feet reach. Each rival predicts the furthest
   native actor position and the activation outcome on the
   staged read; rivals must differ observably.
2. **The discriminating native session (one start; a second
   only for a delivery failure, never a third).** Disposable
   work runtime, fresh L1_3 (slot0 staging only in work /
   `runs/<id>/`): drive the actor by ground clicks toward
   the west arch/corridor (route office->arch->corridor was
   partially driven in the earlier Gryn first-entry work;
   the west-arch clicks there were unconfirmed and are not
   evidence), record the native actor projection at the
   west end, then cursor hover/click activation attempts on
   the mask points with a LoadArea positive control (area /
   owner registry change to L1_2_e_L1_3). Standing runtime
   scope derives afresh from AGENTS.md and the live STATE
   mode at `begin`; the planned session count is an
   estimate, not the authorization.
3. **Conditional port correction only on a bound rule.**
   Bound = the native feet/activation rule identified in
   steps 1-2, applied at its implicated site
   (`Player.blocked` footprint, `native_trigger_domain`, or
   the `walk_exit_plan` approach rule) so the ordinary
   exit walk — not exit-select — uses the bound domain;
   pin `test_exit_goal`, `test_exit_point` and the
   placed-terminal fresh L1_3 -> L1_2 consumer route. If
   the native rule matches the current port rules, the
   unbound approach-ring assumption is replaced by the
   native-bound domain pin; no radius expansion either way.
   If feet walkability binds but activation is unreachable
   from every reachable position, there is no formula
   change beyond the named boundary: close PARTIAL and park
   this edge (exit-select remains the verified port route).
4. **Spare starts** only for consumer acceptance of a
   landed correction or the one delivery-failure retry;
   otherwise surrendered.

Close rule: COMPLETED only if feet walkability and the
activation domain are bound natively AND the ordinary
(non-exit-select) exit walk from the fresh entrance is
reproduced in the port consumer under the bound rule with
tests green. PARTIAL if the rule binds but activation is
unreachable, if delivery fails after the retry, or if rivals
stay tied. G2 remains PARTIAL after this cycle in every
outcome (integrated fresh start beyond this route and
native-comparison walking on other edges stay open). The
capacity branch stays PARKED (no third successor absent the
new positive evidence named above); the G3 level leg
(C623 boundary and its reopening conditions), trigger time,
RL_24/P55/Diary (C8) and the retaliation route stay
closed/parked.

## Optimization / operations

No measured bottleneck was demonstrated this interval; the
offline scan and static reads were cheap. The operational
lesson is again methodological and already applied: the
pre-registered runtime prediction (mask zero -> stop) is
what made three starts sufficient to close a three-cycle
edge honestly. No tooling cycle is justified.

## Independent check performed

Read AGENTS.md, docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md
(whole), AUTONOMOUS_RE_STATE.md header through Iteration
2851, AUTONOMOUS_RE_LOOP.md, AUTONOMOUS_RE_GLOBAL_PLAN.md,
AUTONOMOUS_RE_TASK_PLAN.md RE-C627 r1, AUTONOMOUS_RE_REPORTS.md
(2849-2851), AUTONOMOUS_RE_USER_ACTIONS.md and
reviews/workflow-status.json; ran
`python tools/re_workflow.py status` (RE-C627, review
pending early on the final-attempt boundary after three
starts, no reporting pending). Independently re-read all
three evidence files whole (node-children-mask,
script-param-mask, runtime-mask-zero) and checked counts
against their stated populations. For the successor, read
the board's trigger_11 deferred row and the
`tests/test_exit_goal.py` sites (exit_source_goal,
native_trigger_domain, approach-cell plan) statically. No
tests, game, debugger or builds run by the reviewer; the
parent runs checks after the owners finish.

## RESULTS_RU content for the reporter (RE-C627)

"RE-C627, starts 2849-2851, closed PARTIAL. Goal: join the
runtime mask behind the sheet capacity branch and fix the
sheet surface only on a port-available input. Concrete
result: the mask table is filled from a CScript node's
children, not item records (the earlier reading is
corrected); a scan of 35,356 packaged script calls finds
none passing the 0x2000 mask, and with the settings gate off
the setter cannot produce that bit; in one native session
with the sheet open (618 samples) the mask table and the
participant bit stayed zero while the sheet showed the
raised capacity 44.0 and AP 32/36, so the traced script
path is refuted as the source. Main limitation: the
capacity object's flag has no identified writer and no
input the port can use, so the port capacity stays 40.0
against the native 44.0 on this save; the branch is parked
and reopens only on genuinely new positive evidence. No new
gameplay was added. G3 stays PARTIAL; successor RE-C628/G2
takes native-comparison walking at the L1_3 west exit.
Details: reviews/review-RE-C627.md."
