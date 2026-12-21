# Review RE-C626 r1 - town sheet refutes the combat-context reading (x1.1 in town), the level rival is refuted by an XP-edit read, and the branch input is traced to script-driven participant state without a port-available input - close RE-C626 PARTIAL (6 of 10 cycle starts used, 4 surrendered) and select RE-C627/G3 for the runtime mask join and conditional sheet fix

**Verdict: ACCEPT 2843-2848 as executed and recorded within their
stated scopes, corrections included. Decide close_partial:
RE-C626 closes PARTIAL at revision 1 (6 unique starts
2843-2848, all partial; no failed, interrupted or unfinished
starts; the four remaining ceiling starts are surrendered
with the cycle, not transferred). The cycle completes the
plan's discriminating observation - the town sheet on
crafted-dword7 shows the x1.1 capacity (44.0, AP 32/36), so
the C625 combat-context reading of the branch is WITHDRAWN
and the port's no-flag town values (40.0/36/28) are wrong for
this save - and it refutes the level rival with the second
native read (2846: XP edit to level 4, branch stays on). It
does NOT close completed: the r1 close rule reserves
COMPLETED for a rule bound to a port-available input and
fixed at the sheet surface with crafted values pinned, and
no such input was bound - the chain ends at script-driven
participant state (2847-2848), the runtime mask value was
never read, and no port change landed. PARTIAL is the close
the plan prescribes when the flag/join itself remains the
sole remainder. Extending the same cycle was considered
(four ceiling starts remained) and rejected: the remaining
work is a different method - a runtime join of the mask
table / first-participant flags during a sheet-open session,
plus the evaluator-dispatch identification - which is a
successor outcome with its own acceptance, not more static
hops in this cycle. Successor RE-C627/G3 (N=6,
baseline/review baseline 2848) is the final attempt on this
edge: it must read the runtime mask early and identify the
script command / participant item list, and fix the sheet
surface only on a port-available input reproducing every
retained point; if it ends partial without that input, the
capacity branch is parked as a named boundary and no third
successor is opened on the same edge without genuinely new
positive evidence. The level-4 worn-effect divergence stays
the C619/C623 boundary. G3 stays PARTIAL. No user action
required.**

This is the end-of-budget review at the sixth start (2848),
per the r1 plan ("Review on acceptance or boundary after
the bounded steps below; in any case after the sixth start
(2848)"). Both planned native sheet reads are spent; the
static chain reached its named boundary at 2848.

## What is actually achieved (2843-2848)

- Town sheet read (2843, crafted-dword7, town): AP 32/36,
  Вес 48.2/44 - capacity 44.0, the x1.1 value, without
  combat. The C625 combat-context reading is withdrawn (it
  was an inference from actor sampling); R_skill6 and the
  settings-gate rival are refuted by the frame. The port's
  no-flag 40.0/36/28 does not match this native town sheet.
  Surviving rivals at that point: level-correlated or
  saved-source.
- Flags-setter lead (2844, static): the person+0xf8 setter
  (0x14009b52, same settings gate, mask parameter, ORs the
  bit) is located in the sheet cluster, but no world-table
  person row carries 0x2000 in any of 1670 fast samples -
  the branch object is display-side.
- Setter caller / mask table (2845, Ghidra): FUN_14009b38
  has one caller (0x14041298) ORing the mask from the
  runtime table 0x14089740 (element 0) into the person from
  the world; the table is filled per slot from item records
  (type [item+0x3c]=0x16, mask [item+0x48]) and is zero at
  load.
- Level-edit sheet read (2846, second and final native
  read): crafted-dword7 with only the XP dword lowered
  19389 -> 900 (level 4) still shows x1.1 (Вес 48.2/37.8 =
  34.4 x 1.1 from the native's own level-4 constitution 9).
  The level rival is REFUTED; the input is a save/runtime
  value the XP edit did not change. Port 38.4 (con 11) vs
  native 37.8 and port AP max 38 vs native 32 are the
  C619/C623 worn-effect gate boundary, not this branch.
  Caveat recorded: the XP edit also clamps stats, so it is
  not a pure level edit - but the level fell 20 -> 4 while
  the branch stayed on.
- Participant mask chain (2847, Ghidra): the +0xf8 mask is
  OR'd into the FIRST ACTIVE PARTICIPANT (world+0x1cf4/
  0x1cf8 bitmask); FUN_14038fa8 fills the table from an
  object's +0x18 item list (type 0x16 -> mask [item+0x48]);
  its sole caller is FUN_14039888, dispatching by id via
  DAT_14088ddc.
- Mask-filler callers (2848, Ghidra): FUN_14039888 is
  called from the CScript evaluator family (FUN_1403a010,
  the node evaluator the port documents, and FUN_1403a914).
  The x1.1 capacity input is script-driven participant
  state, not a simple save stat; no port-available input
  is bound.

## Corrections and fragmentation assessment

- The C625 combat-context claim is superseded by 2843's
  direct town read; the C625 closure/review record it as a
  named boundary, which this review corrects in place by
  reference (the archived C625 records stand; 2843 is the
  correction evidence). The level reading of 2843 is in
  turn refuted by 2846. Both corrections are preserved in
  the iteration reports, not rewritten.
- Fragmentation risk: 2844-2848 are five successive
  one-hop chain extensions. Each hop was a real narrowing
  (setter -> caller -> mask table -> participant -> filler
  -> evaluator family), so the interval was not wasted, but
  the pattern - static hop per start, runtime mask never
  read - must not repeat. RE-C627 therefore orders the
  runtime join first among its discriminating steps and
  carries the anti-fragmentation stop stated in the
  verdict.

## What is NOT established (labels)

- Native (captured observations, crafted saves only): town
  sheet x1.1 on crafted-dword7 (2843); x1.1 persists at
  level 4 after the XP edit (2846, with the stat-clamp
  caveat).
- PROVEN_STATIC (Ghidra call chains): setter, sole caller,
  mask table, first-participant OR, item-list filler,
  evaluator-family callers (2844-2848).
- PORT_ONLY / unbound: no port-available input for the
  branch is identified; the port keeps the no-flag
  capacity (40.0 on crafted-dword7 vs native town 44.0;
  38.4 vs 37.8 on the XP-edited save, the latter explained
  by the worn-effect gate). The runtime mask value, the
  script command that sets it, the identity of the +0x18
  item-list object, and whether any item carries mask
  0x2000 are all unobserved.
- Unsupported: any rule fitting the branch by level, by
  save constant, or by the sampled actor flag. The level-4
  pair (port 27/38 vs native 20/32) remains the C619/C623
  worn-effect divergence, never mixed with this branch.

## Successor RE-C627/G3 (baseline/review baseline 2848, N=6)

Continue the script-driven mask source with a runtime-first
order: (1) identify the evaluator dispatch path
(FUN_1403a010/FUN_1403a914 -> FUN_14039888 by id via
DAT_14088ddc) to the script command/state that fills mask
table element 0, and which object's +0x18 item list
FUN_14038fa8 reads - offline-check crafted-dword7's items
and templates for type 0x16 records and their [item+0x48]
masks; (2) one sheet-open native session on crafted-dword7
reading the runtime mask table 0x14089740 element 0 and the
first active participant's +0xf8 0x2000 bit, pre-registered
against the predictions (mask carries 0x2000 with the sheet
on the branch vs mask zero, which would break the join);
(3) conditional fix only if a port-available input is bound
that reproduces every retained point (town crafted 44.0/
36/32; level-edited 37.8 at native con 9; Vertas 20.1 and
slot2 41.4 no-flag; combat points) - applied at the shared
capacity site so `capacity_max` display and `_encumbrance`
agree, crafted town values pinned, consumer acceptance
green. If (1)-(2) do not identify a port-available input,
close PARTIAL, park the branch as a named boundary, and
open no third successor on this edge without new positive
evidence. Runtime scope derives afresh from AGENTS.md and
the live STATE mode at begin; the plan's session estimate
is not the authorization.

## Optimization / operations

No measured bottleneck was demonstrated this interval; the
2844-2848 static hops were cheap Ghidra queries. The
operational lesson is methodological (runtime join sooner),
recorded above, not a tooling cycle. Static chain extension
without a runtime read is not renewed in RE-C627.

## RESULTS_RU content for the reporter (RE-C626)

"RE-C626, starts 2843-2848, closed PARTIAL. Goal: separate
town-sheet from combat-sheet capacity on the same crafted
saves and fix the sheet surface only on a bound rule.
Concrete result: the direct town-sheet read on
crafted-dword7 shows the x1.1 capacity in town (44.0, AP
32/36), withdrawing the earlier combat-context reading -
the port's town values (40.0/36/28) do not match this
native sheet; a second read with the XP dword lowered to
level 4 still shows x1.1, refuting the level rival; static
tracing then follows the branch input to script-driven
participant state (setter -> runtime mask table -> first
active participant -> CScript evaluator family). Main
limitation: no port-available input was bound (which script
command sets the mask, and its runtime value, were never
read), so no port formula changed; the level-4 difference
remains the older worn-effect boundary. No new gameplay was
added. G3 stays PARTIAL; successor RE-C627 takes the
runtime mask join and the conditional fix. Details:
reviews/review-RE-C626.md."
