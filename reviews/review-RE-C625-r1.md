# Review RE-C625 r1 - capacity x1.1 branch bound statically to a sheet-object combat-context input (no port fit), runtime AP identity met by movement debits, action_points delivered to the saved-view consumer - close RE-C625 PARTIAL (5 of 10 cycle starts used, 5 surrendered) and select RE-C626/G3 for the town-vs-combat sheet separation

**Verdict: ACCEPT 2838-2842 as executed and recorded within their
stated scopes, corrections included. Decide close_partial:
RE-C625 closes PARTIAL at revision 1 (5 unique starts
2838-2842: one research-only, one completed, three partial; no
failed, interrupted or unfinished starts; the sixth planned
start 2843 and the remaining ceiling starts are surrendered,
not transferred). The cycle reaches the plan's named-boundary
outcome for the capacity leg - the x1.1 input is proven
statically and named as sheet-object combat-context state,
the port's out-of-combat surfaces match the no-flag rule
exactly, and `combat_sim` does not consume `action_points`, so
no port formula change was made - and it exceeds the plan on
the runtime leg: actor+0x1504 is proven to be the spendable
AP pool by measured movement debits and a turn-reset, which
2837 had closed. It does NOT close completed: the close rule
reserves COMPLETED for a bound rule fixed at the implicated
site with the crafted pool/max pinned, and no such fix landed
(the port pool on the crafted saves in the combat context is
still the no-flag 28/30/34 against native current 32/34/38,
and the sheet-object flag itself was never located). The
operator-required consumer wiring landed (2839). Successor
RE-C626/G3 (N=6, baseline/review baseline 2842) separates
town-sheet from combat-sheet capacity on the same crafted
saves - the discriminating read this cycle named but did not
perform - and fixes the sheet surface only on a rule bound
against every retained point. The level-4 worn-effect
divergence stays the C619/C623 boundary. G3 stays PARTIAL.
No user action required.**

This is an early review on the boundary/acceptance reached by
2842, per the r1 plan ("Review on acceptance or boundary ...
in any case after the sixth start (2843)"; spare starts only
for consumer acceptance of a landed fix, otherwise
surrendered). The boundary was established at 2841 and the
runtime leg closed at 2842; a sixth start has no planned work
that could change the verdict.

## What is actually achieved (2838-2842)

- Static classification (2838, no load): the capacity x1.1
  input in `FUN_1400c0ac` is the object's flags word bit
  0x2000 at +0xf8 AND settings[0x1407fc64]+0x8c == 0 (the same
  settings entry the port models for immunities, polarity
  inverted); x1.5 is sheet skill6 >= 5; the AP path
  `FUN_1400c458` computes term = trunc((carried - capacity)/10)
  suppressed by its second argument (the native max/current
  split the 2837 fix mirrors) clamped [5, 60]; the refresh at
  0x14017552 writes the max/current pair. No immediate 0x2000
  setter in the flat disassembly; +0xf8 writes in the cluster
  are bulk init. (2838's actor+0x1500/+0x1504 class reading
  was corrected by 2840: +0x1500 is ENERGY max for the
  sampled class.)
- Consumer wiring (2839, the operator requirement recorded
  after activation): `replay/input_play.py`'s saved hero
  summary now carries `action_points` beside
  `action_points_max`, and the owner view shows
  'AP <max> cur <pool>';
  `test_saved_sheet_summary_in_the_owner_view` passes at both
  sizes with a pool needle. This is the intended-consumer
  acceptance for the 2837 split.
- Native flag sampling (2840, one load, 47 samples): AP
  current moves 38 -> 32 exactly at the SPACE press on
  crafted-dword7 (32 = the x1.1 prediction = native sheet
  current), while actor+0xf8 bit 0x2000 and the settings gate
  stay 0 in every sample. The 2837 constant-38 read is
  superseded (pre-combat state).
- Fast sampling (2841, 728 samples at ~0.1 s): the 0x2000 bit
  never flips; AP max 36 is absent from the actor window
  0x14c0..0x1560. The x1.1 input belongs to the sheet object
  the UI passes, not to a save field of the sampled actor;
  the port's out-of-combat surfaces match the no-flag rule
  exactly (Vertas 20.1, slot2 41.4), and `combat_sim` does not
  consume `action_points` (3/3 retained town reads; see the
  independent check). Named context boundary, no port fit -
  exactly the plan's alternative outcome.
- Runtime AP identity (2842, 942 samples): actor+0x1504 is
  the spendable current AP - turn start recomputes 38 -> 32,
  one ground click spends 11 AP in ten movement debits
  (1s and one 2), the next turn transition resets to 32; the
  flag never flips (second session). The identity leg is met
  with a measured movement debit; no cast was attempted, so
  the cast-time binding is not exercised and the movement
  cost is measured, not derived from a rule.

## Independent check performed

Workflow status (RE-C625 r1, pending early review after five
starts, none unfinished/unreported), REPORTS 2838-2842, the r1
plan, STATE through Iteration 2842, evidence 2841/2842 re-read
whole (2840/2838 via their reports and STATE entries), and
static reads of the port sites: `replay/hero_card.py`
(`action_points_max` unpenalized and `action_points` carrying
the term at lines 492-499; `capacity_max` computed with the
flag argument False at 507-510, with the comment still
calling the branch "still unbound" - now stale wording the
successor should refresh if it touches the site, not a
behavior claim), `replay/input_play.py` (summary carries both
fields at 954-955, owner view reads both at 3785-3786), and
`replay/combat_sim.py` (grep: no `action_points` consumption;
its turn pools are its own profiles, e.g. the FUN_140182c0
turn-start recompute comment at 249-250). No tests, game or
builds run by the reviewer; the parent runs checks after the
owners finish.

## Qualifications and boundaries that stay

- **No capacity fix landed, deliberately.** The x1.1 branch
  input is named (sheet-object flags bit 0x2000 + settings
  gate, statically) but the sheet object itself was never
  located or sampled, and no town-vs-combat sheet read on the
  same save was performed: the crafted level-20 sheets show
  x1.1 and the town reads (Vertas, slot2) show no-flag, with
  level and context still confounded *for sheet display*
  (the SPACE-press pool drop proves the combat turn-start
  value, not the town sheet value on dword7). Fitting by
  level remains forbidden. Successor RE-C626 performs that
  separation: if the town sheet on dword7 already shows
  no-flag, the port surfaces are correct and the boundary
  closes honestly; if it shows x1.1, the saved-view surface
  is wrong on crafted saves and the fix has a real consumer.
- **Runtime identity is met at movement scope only.** The
  debit was measured, not a priori known; movement cost per
  step (mostly 1, one 2) is not derived from a rule, and no
  cast debit was attempted. AP pool claims stay sheet-scoped
  plus this one native combat session; port combat pools are
  unchanged (combat_sim does not consume the sheet pool).
- **Level-4 divergence is not parity and not re-opened.**
  Port 27/38 vs native 20/32 at level 4 (operator pair, never
  mixed with current/max) remains the C619/C623 worn-effect
  boundary; usable in a successor only as a capacity point
  at native effective inputs.
- Crafted dword7/8/9 are artificial saves, not admitted game
  states. G3 stays PARTIAL; G2's native-comparison walking,
  integrated fresh start and occupancy, and the G3 level leg
  (C623 boundary, reopening conditions unchanged) are
  unaffected.

## Cycle disposition

RE-C625 closes PARTIAL at revision 1. The verbatim final
plan (r1) and active reports (2838-2842) are archived under
`reviews/archive/RE-C625/` (`task-plan-r1.md`,
`iteration-reports.md`, `closure.json`) before any live-file
replacement; REPORTS is reset to the RE-C626 header only
after the archives verify. Default applies this with
`verify-transition` + `activate` and dispatches the reporter
for RE-C625 (the one genuinely closed cycle).

## Next coherent outcome (RE-C626/G3, N=6, baseline/review baseline 2842)

Separate the sheet capacity context on the same saves, then
fix the sheet surface only on a bound rule. Early review on
acceptance or boundary; unused starts surrendered. No level
fit, no third sheet experiment, no re-sampling of actor flags
as a capacity discriminator (closed by 2841/2842).

1. **Pre-register rival predictions (no load).** Update the
   rival table with 2838-2842: context (town no-flag /
   combat x1.1), level, skill6, settings gate. For each
   staged save/context pair write predicted capacity AND AP
   max/current before any load; rivals must differ by >=2 AP
   or >=1.0 capacity on the staged read. Retained points:
   town no-flag (Vertas 20.1, slot2 41.4), combat x1.1
   (slot1 52.8, slot3 36.08; dword7 turn-start pool 32),
   crafted level-20 sheet x1.1 (44.0/46.2/48.4, AP
   32/36, 34/36, 38/38), level-4 no-flag at native inputs.
2. **The discriminating sheet reads (at most two native
   starts).** On crafted-dword7, read the sheet as displayed
   in town (capacity, AP max, AP current) - the read C625
   never took - against the combat-context value already
   bound (turn-start pool 32/36, 2842) or a combat sheet read
   if reachable in the same session. A second staged save
   (dword8, or the level-4 control at native effective
   inputs) is spent only if exactly two rivals survive the
   first read and disagree on its prediction. Record
   displayed vs port-computed per context at native
   effective inputs.
3. **Conditional fix only on a bound rule.** Bound = one
   rule, with its input available in the port at the surface
   it governs, reproduces capacity, AP max and AP current at
   every retained point per context (level-4 at its native
   tuple; its worn-effect divergence is not fixed here). If
   the town rule is the no-flag rule the port already
   computes, there is no sheet-surface change to land: say
   so, name the combat-context boundary, and close - do not
   wire `combat_sim` turn pools to the sheet pool inside this
   cycle (that is a separate G4 outcome needing its own
   scoping). If the town sheet shows x1.1 on the crafted
   saves, apply the bound at the implicated site so
   `capacity_max` display and the `_encumbrance` term share
   it for that surface; pin the crafted town values and run
   `test_hero_card`, `test_save_corpus` and the saved-view
   sheet consumer. A level-correlated read alone does not
   bind: the input must be identified (context or the static
   sheet-object setter from 2838's map), never fitted by
   level from the confounded points.
4. **Spare starts** only for consumer acceptance of a landed
   fix, or one cast-debit positive control on actor+0x1504
   (2842's named limit) if the sheet leg settles early and a
   cast is reachable in the same staged session setup.
   Movement-cost derivation is not this cycle's outcome.

Runtime scope derives afresh from AGENTS.md and the live
STATE mode at `begin` under standing authorization (native
dynamic authorized in the current mode); planned loads (an
estimate, not the authorization) are the sheet reads in step
2, inside `runtime/disposable/work` only. No
authoritative/legacy writes; crafted saves only there and
under `runs/<id>/`. The G3 level leg, trigger time,
RL_24/P55/Diary (C8) and the retaliation route stay
closed/parked.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.

## RESULTS_RU content for the reporter (RE-C625)

Required coverage, 60-120 Russian words: cycle/range RE-C625,
2838-2842, closed PARTIAL; goal the capacity branch behind
the AP overload term plus the runtime AP field; concrete
result - statically the x1.1 capacity input is a sheet-object
flag in combat context (the port's town sheet already matches
the game there, so no formula was changed), actor+0x1504 is
now proven to be the spendable AP pool (turn start 32, one
click spent 11 AP, reset next turn), and the saved hero
summary now shows 'AP <max> cur <pool>'; main limitation -
the sheet flag itself was not located and the town-vs-combat
sheet read on the same save is still open (port pool on the
crafted saves 28/30/34 vs native combat current 32/34/38),
and the level-4 pair remains the recorded worn-effect
divergence, not parity; say explicitly that no new gameplay
route was added (one consumer display wiring and native
measurements; no port formula change). Reference this review.
