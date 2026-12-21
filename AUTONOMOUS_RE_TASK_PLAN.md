<!-- re-plan {"cycle_id":"RE-C627","revision":1,"status":"active","type":"investigation+conditional fix: join the runtime mask behind the sheet capacity branch (identify the CScript evaluator dispatch that fills mask table element 0 and the +0x18 item-list object offline, then one pre-registered sheet-open native read of mask table 0x14089740 element 0 and first-participant +0xf8 on crafted-dword7), fix the sheet surface only on a bound port-available input reproducing every retained point","global_milestone":"G3","baseline_iteration":2848,"review_baseline":2848,"N":6,"latest_review":"reviews/review-RE-C626.md","cycle_hard_max":10,"next_iteration":2849,"review_by_iteration":2855,"review_by_exclusive":true,"review_due_after_iteration":2854,"planned_game_sessions":1,"game_sessions_max":2} -->
# RE-C627 r1/G3 - Join the runtime mask behind the sheet capacity branch, then fix the sheet surface only on a bound port-available input

[Review C626 r1](reviews/review-RE-C626.md) · [C626 closure](reviews/archive/RE-C626/closure.json) · [C626 r1 final plan](reviews/archive/RE-C626/task-plan-r1.md) · [C626 r1 reports](reviews/archive/RE-C626/iteration-reports.md) · [Town-sheet evidence](evidence/rl5-c626-town-sheet-x1_1-20261221.json) · [Flags-setter evidence](evidence/rl5-c626-flags-setter-lead-20261221.json) · [Mask-table evidence](evidence/rl5-c626-setter-caller-mask-table-20261221.json) · [Level-edit evidence](evidence/rl5-c626-level-edit-x1_1-stays-20261221.json) · [Participant-chain evidence](evidence/rl5-c626-participant-mask-chain-20261221.json) · [Filler-callers evidence](evidence/rl5-c626-mask-filler-callers-20261221.json) · [Capacity/AP static evidence](evidence/rl5-c625-capacity-ap-static-20261221.json)

**Predecessor closed honestly.** RE-C626 closed PARTIAL at
six starts (2843-2848, all partial; the four remaining
ceiling starts surrendered): the direct town-sheet read on
crafted-dword7 (2843) shows the x1.1 capacity in town
(AP 32/36, capacity 44.0), withdrawing the C625
combat-context reading, which was an inference from actor
sampling; R_skill6 and the settings-gate rivals fall with
the same frame. The port's no-flag 40.0/36/28 does not
match this native town sheet. The second native read
(2846), with only the XP dword lowered 19389 -> 900
(level 4), still shows x1.1 (37.8 = the native's own
level-4 con 9 base 34.4 x 1.1), refuting the level rival;
the recorded caveat is that the XP edit also clamps
stats, so it is not a pure level edit. Static tracing
(2844-2845, 2847-2848) follows the input through the
sheet-cluster person+0xf8 setter, its sole caller
(0x14041298) ORing the runtime mask table 0x14089740
element 0, the OR into the first active participant, the
FUN_14038fa8 filler reading an object's +0x18 item list
(type [item+0x3c]=0x16 -> mask [item+0x48]), and finally
the CScript evaluator family (FUN_1403a010, FUN_1403a914)
as the filler's callers. No port-available input was
bound and no port change landed. Unobserved: which script
command/state fills mask table element 0, which object's
+0x18 list is read, whether any worn/owned item carries
mask 0x2000, and the runtime mask value while the sheet
is open. The level-edited save's remaining divergence
(port 38.4/AP max 38 vs native 37.8/32) is the C619/C623
worn-effect gate, and the level-4 pair (port 27/38 vs
native 20/32, never mixed) stays that boundary.

## Outcome

The capacity branch input is either joined to a
port-available input (identified script command/state, or
a template/item trait the port already models) that
reproduces every retained point, and the sheet surface is
fixed at the shared capacity site with crafted values
pinned and consumer acceptance green; or the runtime join
shows no such input is reachable from port-available
state, the branch ends as a named boundary, and this
cycle closes PARTIAL. **This is the final attempt on this
edge**: C625 named the branch, C626 separated its rivals;
a partial close here parks the capacity branch with no
third successor absent genuinely new positive evidence
(a named script command or a port-modelled state), and
static chain extension without a runtime read does not
renew it. Review on acceptance or boundary; in any case
after the sixth start (2854). Unused starts surrendered.

- **Offline identification first (no load; at most two
  starts).** (a) Evaluator dispatch: from FUN_1403a010 /
  FUN_1403a914 through FUN_14039888's id dispatch
  (DAT_14088ddc), name the script command(s)/state that
  fill mask table element 0 (0x14089740) - the command
  name or node kind the port's CScript evaluator already
  documents is the target, not another hop of anonymous
  callers. (b) Item-list identity: which object's +0x18
  list FUN_14038fa8 reads, and its join to the first
  active participant. (c) Offline item check: over
  crafted-dword7's worn/owned records and their templates,
  enumerate type-0x16 records and their [item+0x48] masks -
  does any item the save carries hold mask bit 0x2000?
  Write the predicted runtime read before any native
  session: mask-table element 0 value and first-participant
  +0xf8 bit 0x2000, per hypothesis (script-set before load;
  item-derived; join wrong object).
- **The runtime join (one native start; a second only if
  the first is a delivery failure, never a third native
  sheet experiment).** Sheet open on crafted-dword7 in the
  disposable work runtime, town: read mask table
  0x14089740 element 0, the first active participant's
  +0xf8 0x2000 bit, and the displayed capacity/AP in the
  same session. Discriminating predictions, written
  before the load: mask carries 0x2000 and the participant
  bit is set while the sheet shows x1.1 (join holds; the
  setter's source is the script command named offline);
  mask is zero while the sheet shows x1.1 (the traced
  chain is not the sheet object's source - stop, name the
  boundary, do not extend the chain). Record displayed
  vs port-computed at native effective inputs.
- **Conditional fix only on a bound port-available
  input.** Bound = one rule whose input the port holds at
  the sheet surface (a template/item trait, or script
  state the port models at that surface) reproducing
  capacity, AP max and AP current at every retained point:
  town crafted-dword7 44.0/36/32 (2843); level-edited
  37.8 at native con 9 (2846, native effective inputs);
  Vertas 20.1 and slot2 41.4 no-flag; combat points
  (slot1 52.8, slot3 36.08; dword7 turn-start pool 32/36,
  2842). Level-4 worn-effect divergence is not fixed here
  (its points enter only at native effective inputs). On
  a bound rule, apply it at the shared capacity site in
  `replay/hero_card.py` so `capacity_max` display and the
  `_encumbrance` term agree; pin the crafted town
  capacity/pool/max; run `test_hero_card`, `test_save_corpus`
  and the saved-view sheet consumer on a crafted save. A
  runtime mask read alone does not bind: the port input
  must be identified, never fitted by level, never per-save
  constants, never the sampled actor flag. If no
  port-available input is bound, there is no formula
  change: say so, name the script-state boundary, and
  close PARTIAL per the anti-fragmentation stop above.
  Wiring `combat_sim` turn pools to the sheet pool stays
  a separate G4 outcome, not folded in.
- **Spare starts** only for consumer acceptance of a
  landed fix, or the one delivery-failure retry of the
  runtime join; otherwise surrendered.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow
   status. Runtime scope derives afresh from AGENTS.md and
   the live STATE mode under standing authorization (native
   dynamic authorized in the current mode; the metadata
   estimate is not the authorization). Executable runtime
   only `runtime/disposable/work`; crafted saves only there
   and under `runs/<id>/`.
2. Offline identification and pre-registered runtime
   predictions before the native session; the runtime join
   in dependent order; conditional fix and consumer
   acceptance in the same outcome when bound.
3. Early review on acceptance or boundary; the
   anti-fragmentation stop is part of acceptance - a
   second chain extension without the runtime read is a
   failed outcome for this cycle, not progress.

## Verification and limits

`python tests/test_hero_card.py`, `python
tests/test_save_corpus.py`, the saved-view hero-sheet
consumer on a crafted save if the fix lands; plus `python
tools/validate_evidence.py` and workflow status. A gated-Tk
skip is not coverage.

Native reads are captured observations for the staged
saves/contexts only; crafted saves are artificial. The
2846 level-edit caveat stands (stats clamp; not a pure
level edit). The level-4 worn-effect divergence, the G3
level leg (C623 boundary and its reopening conditions),
trigger time, class model and unmeasured classes stay
unchanged. Movement cost per step stays measured-not-derived
(2842). G3 remains PARTIAL after this cycle in every
outcome; G2's native-comparison walking, integrated fresh
start and occupancy stay open. RL_24/P55/Diary (C8) and the
retaliation route stay parked.

Withdraw root and children before updates. No authoritative
or legacy writes, no push, no game data/PNGs/saves in
commits. Protect unrelated changes.

## Accounting

Cycle baseline **2848** (RE-C626 closed PARTIAL at six
starts, four ceiling starts surrendered). Review baseline
**2848** (factual STATE high-water covered by the C626 r1
review). N = **6**, the workflow default min(6, 10 minus all
cycle starts). First possible start **2849**; review due
when the sixth start above 2848 is consumed (2854) or
earlier on acceptance/boundary.

## Close rule

At review this cycle closes honestly: COMPLETED only if a
port-available input for the branch is bound and the sheet
surface is fixed with the crafted town capacity/pool/max
pinned and consumer acceptance green. PARTIAL if the
runtime join holds but no port-available input exists
(named script-state boundary), if the join breaks (mask
zero with the sheet on the branch), or rivals stay tied.
In the PARTIAL case the capacity branch is parked: no
third successor on this edge without genuinely new
positive evidence (a named script command or port-modelled
state), and the next successor must select a different
gap. No third native sheet experiment beyond the join's
delivery-failure retry, no level fit, no static-chain
extension as a substitute for the runtime read.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
