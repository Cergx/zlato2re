# RE-C664 r2 review — close COMPLETED at revision 2, successor RE-C665 (asset36 census via NativeDelivery)

DISPOSITION: close-completed

Verdict: **Corrective r2 acceptance is met as bound. RE-C664 closes
COMPLETED at revision 2 with three counted starts (2981, 2982, 2983;
three interval starts and seven ceiling starts surrendered at this
early acceptance review; r2 budget was N=6, review_baseline 2980).**
Reviewer independently re-read the primary artifacts (not only the
finishes): `replay/placed_terminal.py` planning/execution ranges,
`tests/test_exit_goal.py` corrective tests, `runs/re-2981/repro_before.json`
+ `repro_after.json` (8 routes, JSONL), the three corrective evidence
JSONs, `automation/native_delivery.py`, `runs/re-2982/delivery.jsonl`
(all rows), `runs/re-2982/reset-after.json`, drive14 timestamps in
`runs/re-2980/drive14.jsonl`, and the 2983 skill section.

## Judgement points

1. **Purity (A) — met.** `walk_exit_plan` snapshots the exact record
   state (`.get('state')`, incl. `None`) before `set_state(door,1)`,
   restores by direct record write in `finally` (placed_terminal.py
   ~5368-5375, ~5453-5458), so success, refusal and re-plan paths all
   restore; the plan carries `door_open` on both feet and approach
   kinds and `_apply_plan_door` in `walk_exit_go` (~5598-5605) applies
   it at execution only (initial plan and replans). Tests pin REAL
   door states 0→0 plus the checkpoint `_walker_doors_field()` {}
   on success/refusal/re-plan (`test_exit_goal.py` ~371-404), and
   repro_after shows doors 0→0, field {} on all 8 routes (before:
   0→1 + leaked `{"doors":{door:1}}`). Residual set_state sites
   5921 (`_apply_walker_doors`, checkpoint restore) and 5973
   (`_door_toggle`, explicit walk_door interaction) are execution/
   interaction, not planning — agreed, no planning mutation path
   remains (the active-edge and l25 branches after the snapshot
   block contain no set_state). Note: no test pins a `None`-state
   door separately; coverage is by construction (the snapshot tuple
   stores `.get('state')` verbatim and restores it directly), and
   `_walker_doors_field` excludes `None` either way. Non-blocking.
2. **Admissibility (B) — met.** Geometry stays in `walk_exit_plan`;
   `walk_exit_go` fail-fast checks exact-edge `walk_target_supported`
   before planning/walking (~5582-5595) and the `walk_travel` gate
   remains as backstop (6108-6120). Exactly five exact tuples added
   (~187-194: assets 42/39/49/23/1), no `WALK_DESTINATIONS` widening;
   each proven by real in-process handoff (repro_after 8/8 exact
   packaged entries; test ~406-430 asserts entry name + level per
   route, and the unsupported-edge test asserts walker unmoved).
   Blocked-mask fallback pinned: approach plan when centres blocked
   (test ~432-453, asset57), refusal with door preserved when nothing
   free. Door edges 42/39/49 remain PORT_ONLY (plan `door_open`
   model), never labelled native parity. No unjustified widening;
   the consumer (`walk_exit_go`→`walk_travel` handoff) is exercised
   end-to-end for all eight routes.
3. **Native mechanism (D) — met, measurements reproduce.**
   `NativeDelivery` preserves the OMP control check on every click
   (`require_control_ready` via `_check`, called in
   click_screen/double_click_screen), (pid,hwnd) window selection
   (`select_window(..., pid, hwnd)`), sampler owned in-driver
   (start/stop_sampler, continuous), stall-reissue-once then stop.
   PK1: delivery.jsonl shows ONE `pk1_t11_rep` click after one pan;
   2 s polls trace the hero across the map (41.0 s click→midload
   poll; driver result elapsed 44.3 s) and the continuation snapshot
   confirms arrival L1_2 (3714,463)/(309,51). Reviewer recomputed
   drive14 gate (t=1797965312.015) → `t11_arrival` (1797965488.331)
   = **176.32 s** to the same arrival — the old-vs-new A/B
   (~176.3 s/~10 orders → ~44 s/1 order) is real, not stale output:
   a no-op mechanism could not produce the continuous poll trace or
   the level change. PK2: rep click (835,202) → hero frozen at
   (3714,463) for the full 300 s watch (rows to elapsed 300.76,
   settle to 363.6); one walker-free mask-cell click → arrived
   (8,324) in ~3 s. Lesson sound. PK4: reviewer recomputed 1.05 s
   poll intervals from delivery.jsonl — single mean 104.6 px/s,
   double mean 96.6 px/s including the 59.7 px/s arrival-decel
   interval (excluding it, double ≈102.7, still ≤ single): refutation
   sound in direction and magnitude; scope is open-ground walk
   polls (recorded limitation). PK3: honestly NOT OBSERVED — no
   combat entry on either walk and no proven combat route in the
   lineage; the mechanism's stall-reissue is designated path, not a
   confirmed combat rule. Cleanup: reset-after.json
   baseline_hashes_match true, work root only. No overclaim found
   in evidence/finishes beyond the two non-blocking wordings below.
4. **Standing instructions (E) — met.** AGENTS.md "Native character
   delivery" carries only confirmed rules (mechanism use, camera-
   first one order, walker-free mask cell, stall-reissue-once,
   owned sampler, double-click prohibition, planning purity/
   fail-fast separation) plus the port-side rules from 2981. The
   managed skill states PK3 NOT OBSERVED verbatim. Two wording
   notes, non-blocking and not reverted per assignment: AGENTS.md
   calls stall-reissue "also the combat wait-for-turn + re-click
   path" — read as mechanism design intent; PK3 itself is recorded
   untested in evidence + skill limitations. The double-click
   prohibition is written without its open-ground scope qualifier,
   but the prohibition direction is conservative and the scope is
   recorded in the 2982/2983 evidence limitations.
5. **Close now — yes.** Acceptance (A)-(E) of the frozen r2 decision
   rule is reached after 3 of 6 starts: unused starts are surrendered
   at review by rule; no remaining probe in r2 scope could change
   the verdict (PK3 needs a proven combat-entry route, which is a
   new question, not a corrective gap). Successor **RE-C665** takes
   the deferred r1 scope: asset36 census-first L1_2 pedestrian exit,
   now driven through `NativeDelivery` (no copied scaffolding),
   with purity/fail-fast as the port substrate.

## Supported behavior / limits

- Port: planning pure on all 8 fixed routes incl. refusal/re-plan;
  admissibility fail-fast with zero movement on refusal; 8/8 exact
  handoffs in-process; blocked-mask approach fallback pinned.
  Door opening for 42/39/49 stays PORT_ONLY.
- Native: one mechanism delivered PK1 (far one-order) and PK2b
  (mask-cell) transitions; PK4 refuted on open ground; PK3 not
  observed. PK1 proven from the loaded gate save, not the exact
  fresh-start post-Kotar frame; PK2 distance short. Both recorded.

## Corrections / dependencies / optimization

- Corrections required: none blocking. Carried notes: (i) None-state
  door purity is constructive, not test-pinned — successor census
  tests touching doors should pin it if a None door is ever in
  scope; (ii) AGENTS.md combat-path phrase and PK4 scope qualifier
  as above — parent may narrow wording later, no revert here.
- Dependencies: none outstanding for close. Tests cited
  (17+5+3+3) were reported by the executing starts and are
  re-run by the parent after this review; this reviewer did not
  re-run tests (strategist boundary) but read the pins against the
  code paths they claim to cover.
- Optimization, honestly: the measured bottleneck was eight copied
  driver scaffolds and a 176.3 s/~10-order route; the mechanism's
  measured proxy is ~44 s/1 order to the same arrival/state
  (reviewer-recomputed timestamps), plus one module replacing
  drive6-drive14 duplication. No speculative further optimization
  is prescribed.
- User assistance: none required; USER_ACTIONS says so.

RE-C664 closes COMPLETED at revision 2. Successor RE-C665 plan,
archives and transition receipt were prepared in this dispatch;
activation, STATE alignment and the closed-cycle reporter remain
with their owners.
