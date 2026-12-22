# RE-C652 r1 review — acceptance met; close COMPLETED, wounded idle+rest healing bound through the kotar rest consumer

Verdict: **ACCEPT 2967 as executed and recorded; close RE-C652 COMPLETED at revision 1
with one counted start; five interval starts and nine ceiling starts surrendered at
this early acceptance review.** The r1 decision rule is met: idle and rest heal counts
are bound on one wounded native actor/state by a fresh measurement (idle window +12
over 3600 game-seconds; native 1h rest +10 with uniform ~360 game-second spacings
against ~306 idle spacings) **and** the staged kotar_terminal rest pin passes against
the bound counts with controls intact. No formula divergence was found, so no product
formula change landed; the only product edit is the PORT_ONLY label removal on the
rest print, which the plan allowed only insofar as the bound rest segment supports it.

## Independent verification (decisive claims re-checked against raw artifacts)

- **Census and pre-registration frozen before any load, rivals discriminating.**
  `runs/re-2967/census.json` (reviewer re-hashed: 55d7b0a4…, matches evidence) recomputes
  the Dec-12 traces pre-load — idle spacings ~306, rest rate-60 window 10 heals LIFE
  6->16 with spacings 356.4–363.6 — the positive control the plan required, re-found
  before any fresh measurement. `prepare.py` writes `preregistration.json` (68647cab…,
  re-hashed) from the bound slot4 sheet (con 7, skill20/d31 = 2, edi 306, max 36,
  sheet diffs [] after the LIFE-only install) before any load: R1 preserved-credit
  predicts 11–12 rest heals with mixed ~360/~240 spacings for every pending in
  [0,306); R2 quantized (the port model) predicts 10 uniform ~360; R3 predicts 0;
  R4 predicts ~260/~168 spacings. A count is discriminating for every pending, so no
  fit to a measured pending was possible.
- **Idle count bound; gap heals counted by LIFE levels, dated segments bracket them.**
  Load1 (PID 4328) sampler starts pre-confirm; first valid sample t0 is LIFE 4,
  rate 1.0 (`idle.json`, 8b8f9ffb… re-hashed). The window (t0, t0+3600] contains
  5 dated heals (LIFE 4->9 by 22:42:23), a 4-heal untraced gap closed only by LIFE
  levels (9 at idle1 last sample -> 13 at idle2 first sample, d8b1e427… re-hashed),
  and 3 dated heals in `idle2.json` before the window end (23:07:57, 23:12:57,
  23:18:12; next heal 23:23:13 is outside): LIFE 4->16 = +12. No other LIFE source
  exists in this segment (rate 1, no combat or input, ENERGY constant 33), so the
  count is bound even though the four gap spacings are not individually dated; the
  dated spacings before and after the gap are 299.9–316.0 (0.25 real-s sampling =
  ±15 game-s quantization around 306). `analyze.py` joins exactly these raw traces
  and asserts window==port idle healing before writing analysis.json.
- **Pending ~230 is inferred, and the counts do not depend on fitting it.** First-heal
  offset is 76.02 game-s from t0, so pending0 = 306 − 76.02 ≈ 230 (±15 quantization,
  **not** a direct credit read). The idle count (p+3600)//306 = 12 already holds for
  any pending ≥72, and the sequential quantized rest count is 10 for every pending
  (first heal at tick 1–3, then every 3rd of 30 ticks), so the claimed robustness on
  [215,245] is conservative. A stale or misattributed pending cannot manufacture the
  rest result below.
- **Rest discrimination is spacing-based and pending-independent.** Load2 (PID 5232,
  same wounded file re-staged, sheet unchanged) opened the rest selector, armed the
  fast sampler before the moon click, and selected 1h. `rest.json` (3edc4ec4…
  re-hashed) shows exactly 10 rate-60 heals, LIFE 11->21, spacings 356.4–363.6 uniform
  ~360, then rate-1 heals resuming at 306.0–307.1 spacings with the first post-rest
  gap 306.4. R1 (preserved credit) predicts 306 spacings in rest mode and 11–12 heals
  at nominal 3600 for every pending (analyze.py: R1 min is 11 even at T=3470) — both
  the count and every spacing refute it for this state; R3 (0) and the R4 flag
  spacings (~260/~168) are likewise excluded **for this state/mode**. Two loads are
  one actor/state in two modes, stated in the evidence, not two independent samples;
  the rest load started at LIFE ~11 (first sample) because setup time at rate 1 healed
  before the moon click, still leaving room 25 to the cap 36 — the cap cannot mask
  the count of 10.
- **Cleanup/session integrity.** Both launcher manifests re-hashed by the reviewer
  (e4c512d6…, 6373d5d1…, matching evidence): COMPLETED, focused, window closed,
  disposable reset verified, no cleanup errors; both launch logs show
  `baseline_hashes_match: true`. The wounded LIFE 4 was installed only by
  `save_editor` on the disposable work copy (wounded sha 824abf9f… re-hashed;
  authoritative slot4 untouched, source sha in preregistration).
- **Consumer acceptance through the real path.** `test_native2967_idle_rest_and_terminal`
  (tests/test_life_regen.py) builds the bound state (con 7/skill 2, LIFE 4, cap 36),
  asserts idle advance(3600)=12, then drives the **actual** `KotarTerminalSession._rest`
  (finish_rest clock + `LifeRegen.advance_rest_hours`) and asserts the print
  `LIFE regen: +10 (now 26).` A preserved-credit model would print +12 (credit 158
  after idle; (158+3600)//306 = 12) and a clock-only model would print nothing — the
  pin discriminates the model, and because the counts are pending-invariant (above),
  the manually staged credit 230 is representative, not a fit. Final logs re-read:
  life_regen 6, scenario_demo 9, kotar checkpoint 50, combat_sim 138, spellbook 4 =
  207 OK, controls intact (guardhouse intervals, skill20=0 gate, rest choices
  {1,3,6,12,24}, C651 fireguard, C650 books).

## Limits stated plainly

- **Pending0 is inferred, not read** (±15 game-s from first-heal offset under 0.25 s
  sampling). It is also not the native load2 pending at rest start (a fresh load);
  the verdict does not need it, because rest count/spacings are pending-invariant
  under R2 and refute R1 for every pending.
- **Four idle gap heals are bound by LIFE levels only.** Their individual spacings are
  not dated; the uniformity claim rests on the dated segments bracketing the gap.
  The beat count in the window is direct LIFE evidence with no competing source.
- **One actor/state, two modes.** Load1 idle and Load2 rest are the same installed
  wounded state (LIFE 4 at install; LIFE ~11 by rest start in load2). This binds the
  edi-306 sheet's idle-vs-rest modes, not other sheets, durations or modes.
- **PORT_ONLY label removal is scoped, not universal.** The print label was removed
  only in `_rest`, insofar as this bound segment supports the count model. Native rest
  tick lengths vary (~120 s nominal; retained points note per-hour variance at other
  edi values), and terminal idle `advance` remains unwired (no claim): the removal
  does not prove exact quanta for every sheet or any idle wiring.
- **R4 flag branches remain unidentified in general.** Spacings 306/360 exclude the
  x0.85/x0.55 branches for this state/mode only; the global flag/mode source is still
  the missing observable for any other state.

## Why close COMPLETED, not revise

The decision rule was fixed before the first start and is met on the first start.
Everything still open (pending as a direct read, gap-heal dating, other edi/durations,
R4 flag identity, terminal idle wiring) is a different sample or a different outcome —
continuing in-cycle on them would be exactly the successive test-only revision pattern
the workflow forbids. Successor comparison: (i) another rest duration or edi through
the same consumer — rejected: sample variation of a just-bound model; (ii) direct
pending read (credit watchpoint) — rejected as successor: the counts are already
pending-invariant, so no verdict could change; (iii) terminal idle wiring — rejected:
no idle-time trigger exists in the terminal consumer today, so wiring would invent
the trigger rather than bind a divergence; (iv) live tick/expiry continuation of the
C651 cast — rejected: same cast outcome as C651, which already rejected it as a
successor shape, and no reproduced discrepancy in the aging consumer is named;
(v) global-map transfer — rejected: destination selection still unobserved, prior
slot6 attempt timed out at 1800 s with no bounded route named; (vi) priest save after
trade-purchase dialogue close — deferred: a real named boundary, but extending that
checkpoint profile sprawls across placed_checkpoint schemas while the journey-walk
profile already saves at the priest pre-dialogue, so it is not the smallest bounded
next step; (vii) **native-comparison ground walking on a second area** — chosen: the
G2 ledger's remaining boundary verbatim ("native-comparison walking on other edges"),
a distinct player action on the playable spine, a snapshot position reader with a
retained positive control (slot6 native position trace), the standard route to
L1_2_10 proven in 2967, and a named real consumer (`ground_routes.plan` / placed walk)
whose plan can be frozen before the click.

## Successor RE-C653/G2 (distinct deliverable)

One coherent outcome: bind one native-comparison ground walk in L1_2_10 (same-area
walk only, no exit/door transition) — census the snapshot position reader against its
retained positive control first, pre-register the port `ground_routes.plan` cells and
endpoint for the chosen start/target before any click, then one commanded walk with a
position trace joined stage-by-stage (start cell, traversed cells, endpoint) against
the prediction, landing the staged pin through the ground_routes consumer or fixing
only the implicated site on a bound divergence; or park on the named boundary.
N=6 (workflow default; expected 1–2 starts, contingencies are a second target cell in
the same area and a camera re-click branch), review baseline 2967, first start 2968.
G2 remains PARTIAL; G4 remains PARTIAL. Carried parked boundaries unchanged
(POISON_DMG per C648; sheet-effect gate per C646; 0x20 branch per C630; Training
cross-record stage per C629; tick tail after C631; trigger_11 per C628 — excluded
from the successor target; capacity branch per C627; clock-gated rows per C633;
dark_boiling_blood reopening only on an independently verified learned source per
C650). Optional user help is not required; UA-C023-ATTACH remains deferred.

## Optimization

One counted start carried census, pre-registration, both native loads (idle control
and rest), analysis and the staged consumer pin — the Dec-12 route reuse cost zero
preparation starts, and the retained Dec-12 traces served as the census positive
control instead of a repeat measurement. No speculative optimization is proposed;
the demonstrated bottleneck of recent cycles (delivery/focus) is already resolved by
the standard foreground-allowed route measured in 2965–2967.
