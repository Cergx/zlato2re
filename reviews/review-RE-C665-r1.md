# RE-C665 r1 review — superseded-before-iteration, revise_approach to r2 (PK4 corrective inserted before the asset36 census)

Zero starts consumed in RE-C665 r1 (REPORTS is the empty header-only file, revision 1,
baseline/review_baseline 2983, N=6; sha256 `24814fe1…c8b` byte-identical to the
pre-revision archive `reviews/archive/RE-C665/iteration-reports-before-revision.md`).
The r1 plan (asset36 census first) never began.

## Verdict

**REVISE_APPROACH r1 -> r2 in-cycle** (same cycle ID RE-C665, baseline and
review_baseline 2983 preserved, N=6, hard max 10 intact, 0 preserved starts, first start
2984). Not an empty close plus successor: the corrective serves the same G2 outcome —
the census legs of this very cycle run through `NativeDelivery`, whose double-click and
arrival-watch semantics are now known-defective — no start is consumed so there is no
budget to escape, and a close would only add reporter/activation churn. Zero-start
in-cycle precedent C017/C043/C664-r1. The asset36 census is **not dropped**: it resumes
at 2985 inside the same r2 interval (2984 corrective + 2985–2989 census/contingencies).

## Evidence check (strategist, independently against code and registry)

- **Timing arithmetic verified.** `NativeDelivery.double_click_screen`
  (automation/native_delivery.py:156-168) called `pointer.click_settled(pt)` twice with
  `time.sleep(0.3)` between. `click_settled` (automation/native_pointer.py:138) defaults
  `hold=0.35`; `hold_input` (native_pointer.py:37-50) sends DOWN, waits the full hold via
  `wait_checked` (deadline loop), then sends UP. So click-1 DOWN→UP ≥ 350 ms, plus the
  0.3 s sleep, plus `at()`/guard overhead in the second `click_settled` ⇒ DOWN→DOWN
  ≥ 650 ms before any overhead. HKCU `Control Panel\Mouse`: `DoubleClickSpeed=500`,
  `DoubleClickWidth=Height=4` (regist­ry read this review). 650 > 500: the 2982 "double"
  click could not be recognised as a double-click by the OS threshold path. The PK4
  refutation in evidence/rl5-c664-corrective-2982-20261222.json is **invalid as a
  refutation of double-click run**; its numbers stand only as "two slow clicks at the
  old timing show no speed change".
- **The 2982 PK4 comparison was additionally non-discriminating on its own terms** (same
  evidence file): the single leg ran gate → (2670,1195) while the double leg ran **back
  to the gate** (reverse direction), the double mean 96.7 px/s admittedly includes an
  arrival-deceleration sample of 60, and speeds came from 1 s polls rather than the
  continuous sampler over a common segment. Any one of direction, decel contamination,
  or the ≥650 ms timing defect alone suffices to void the refutation; together they
  void it three times over. Direction lock + sampler common-segment measurement in 2984
  must therefore be explicit, not assumed from "same segment".
- **Actual intervals were never recorded.** `hold_input` stores `down_at`/`up_at` in the
  record `click_settled` returns, but `double_click_screen` emitted only `key1`/`key2`.
  The ≥650 ms figure is inferred from code defaults, not observed in 2982 traces. The
  2984 fix must emit both clicks' actual DOWN/UP timestamps (and derived DOWN→DOWN /
  UP→DOWN intervals) in the delivery event; a "fast" double that is only inferred from
  parameters repeats the original methodological error.
- **`watch_arrival` premature midload exit verified** (native_delivery.py:260-273): the
  first poll with `hero is None` returns `'midload'` immediately, inside the caller's
  budget, without confirming that the hero reappears in the target grid — although a
  level transition passes exactly through a hero-absent load window (the PK1 leg itself
  transited). The retained 2982 drivers treat any non-`'arrived'` result as
  `*_no_arrival_<result>` (runs/re-2982/drive15.py:76-84), so a poll landing in the load
  window mislabels a successful transition. `arrived` was only ever returned on an exact
  grid match — that half is sound and must be preserved.
- **Adjacent defect noted, not silently fixed:** `goto` polls return `False` immediately
  on the first `hero is None` poll (native_delivery.py goto loop). A feet-goal `goto`
  that itself fires a transition can therefore midload-exit before `watch_arrival` is
  even called. 2984 records whether this occurs on its legs; the priced semantics change
  in this revision is `watch_arrival` only, with `goto` revisited in the census start if
  traces show it biting.

## Corrections to parent intent

1. **Triple PK4 flaw, not timing alone.** Parent intent names the timing defect; the
   reverse-direction double leg and the admitted decel sample in its mean are co-equal
   invalidators (above). 2984 therefore locks one start/direction/endpoint for every
   measured leg and measures speed on the sampler's common middle segment only.
2. **Recorded, not parametric, intervals.** The fix emits actual DOWN/UP monotonic
   timestamps for both clicks. Sweep verdicts key on recorded DOWN→DOWN (bands
   ~100/150/200/250 ms, tolerance recorded, not assumed) with UP→DOWN also reported,
   since a game-side recogniser may key on either gap.
3. **OS threshold is necessary, not sufficient.** `DoubleClickSpeed=500` /
   width·height=4 px bounds only the OS recognition path. The game runs under DXWnd
   input translation and may poll input or apply its own timing; game-side receipt
   times are unobserved by this mechanism. A confirmed result therefore proves exactly
   what the cycle needs — *mechanism-emitted doubles at recorded intervals produce run
   in this runtime* — and a no-response result is an **inconclusive boundary**
   (no-recognition by emitted doubles in the DXWnd path), never a renewed refutation.
   Reopening then = an operator human-input positive control under the sampler, or a
   game-side input observer. The operator's report that human double-click ground
   enables run is a lead consistent with the timing defect, not machine evidence either
   way until 2984.
4. **`watch_arrival` contract.** Midload (hero absent) is non-terminal: keep polling
   inside the caller's existing seconds budget, emit each midload observation, and
   terminate only on (a) a grid-match poll → `'arrived'`, (b) budget exhausted with the
   hero present in a non-target grid → `'no_transition'` (last grid emitted), or
   (c) budget exhausted still absent → `'midload'` (name preserved, now meaning
   unresolved-after-full-budget, never success). No budget extension by default.
5. **Run wiring scope.** If confirmed, `goto(double=True)` is enabled with the confirmed
   interval as the recorded default for **prep transits only** (gate→arrival,
   arrival→stand long legs). Priced legs (hover/representative/door/feet) stay single
   clicks so stand assertions and door-state frames keep their semantics; a
   stall-reissue on a prep leg re-issues the same double order, recorded. If not
   confirmed, the double path stays probe-only behind `double_click_screen` and no
   speed claim is written anywhere.
6. **Interleaving.** Singles and doubles interleave in one fixed pre-registered sequence
   (single ×3, each interval ×2 — order frozen before load, e.g.
   S D100 D200 S D150 D250 S D100 D250 D200 D150) so fatigue/order drift cannot masquerade
   as an interval effect; return-to-start singles between legs are unmeasured transport.

## r2 shape (detail and kill criteria in the r2 task plan)

- **2984 corrective (bundled, one start):** mechanism fixes first (fast double-click with
  recorded actual intervals; `watch_arrival` settle-after-midload), unit-pinned with fake
  pointer/snap tests; then the native discriminating experiment on the 2982 PK4 open
  segment (same start/direction/endpoint, camera pinned, mechanism sampler continuous,
  common-middle-segment speed, pre-registered decision table:
  run-confirmed / recognized-no-acceleration / no-response-inconclusive); then
  verdict-driven claim corrections in AGENTS.md + skill
  `zlato2re-native-drive-camera-and-sampler` (2982 evidence untouched; corrective
  evidence written instead) and, only if confirmed, prep-route run wiring with measured
  gain. At most two native sessions (one evidence + one materially-changed delivery
  retry), as elsewhere in this cycle.
- **2985–2989 census resumes** exactly as r1 scoped it (asset36 first, frozen candidate
  order, two-stage selection, closed-phase feet control before rep/door clicks,
  mechanism-only legs, edge-flagged port correction only on a bound divergence), now
  with the corrected mechanism. Review due after 2989 or earlier on acceptance/bound
  park. If 2984 consumes a contingency start, the census interval shrinks accordingly —
  review still lands after 2989 at the latest; no start is invented.

## Owner artifacts and default STATE/NEXT alignment

- Iteration: 2983 (unchanged; equals review_baseline 2983 that verify-revision requires).
- Current NEXT (recommended exact text for default; STATE is default-owned):
  "Verify reviews/transitions/RE-C665-r1-to-r2.json with verify-revision (never activate),
  align STATE, apply revise + status, then begin 2984 under RE-C665 r2/G2 (PK4 corrective:
  fast recorded double-click + watch_arrival settle fixes, then the discriminating native
  run experiment; asset36 census resumes at 2985). Cycle remains open,
  baseline/review_baseline 2983, N=6, 0/6 interval, 0/10 cycle, first start 2984.
  No reporter for r1 (superseded-before-iteration)."
- No user help required; USER_ACTIONS carries the short r2 entry. Unresolved blocker:
  none for the revision itself. Priced r2 risks: DXWnd/game-side double-click recognition
  may differ from the OS path (handled by the decision table's inconclusive branch);
  2982's PK4 segment must re-identify exactly (kill criterion in the plan).
