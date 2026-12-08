<!-- re-plan {"cycle_id":"RE-C464","revision":1,"status":"active","type":"Walked T38–P344–return Journey","global_milestone":"G4","baseline_iteration":2606,"review_baseline":2606,"N":3,"latest_review":"reviews/review-RE-C463.md"} -->
# RE-C464 r1 — Walk from L3_1 to P344 and back in one Journey

## Outcome and accounting

From `--play l3_1` with no checkpoint, use the normal production Journey
exit selector and scheduled Approach to walk T38 to L3_2, reach and close
P344, then walk the exact return edge in the same Toplevel and move the
returned L3_1 Player with the earned P344 state intact. PORT_ONLY/G4.
Baseline/review baseline 2606; **N3, next 2607, review by 2609**, hard
ceiling ten starts. C463 is closed partial, not an open persistence revision.

## Reuse and first unresolved input

- C393 `exact_t38_handoff` binds `l3_1/tg_exit_L3_2.scr/L3_2/L3_2_e_L3_1`
  and asset38, exact landing `(24,154,7)`; C401 `exact_l32_l31_handoff`
  binds `l3_2/tg_exit_L3_1.scr/L3_1/L3_1_e_L3_2`, asset19 and `(194,64,3)`.
  Their representative samples establish resource domains, not reached
  Journey positions. Neither exact tuple is in `walk_target_supported`.
- Reuse the C462 active-mask scheduled Approach, arrival recheck and
  staging/publication recovery. Keep the existing L3_3 edge and C463 Take
  policy; the two new walking rows must not provide a row-point shortcut.
- C399/C400 bind P344 `L3_2.P344_Marvian_Podstrekatel` from the exact entry
  to the existing L3_1 slot3/current-area inputs, with an ordinary
  `l32_target_path_from_current` path, page16871, selectable `[2803]`
  and close write `podstrekatel_povtor=3.0`. `item=1.0` is not a grant.
  Bind the same producer and actual actor row in the Journey receiver;
  no stateless evaluator copy or preseeded override.

## Dependent checkpoints and acceptance

1. **Outbound T38.** Before exposing the row, resolve the exact packaged
   edge/entry and see whether the fresh L3_1 walker reaches the live
   strict-interior active mask with existing collision/lattice, budget and
   deterministic search. Distinguish a search limit/read refusal from a
   negative reachability result. If supported, wire only the exact row
   into the scheduled Approach and staged Journey install. Using the
   production controls from the fresh launcher, see direct Take refuse
   without mutation, positive steps from the live walker, an actual mask
   hit and exactly one L3_2 install at the pinned entry. No guessed
   placement, teleport, representative-point fallback or unbounded search.
2. **L3_2 interaction.** In that installed panel select P344 and use Go,
   retaining actual arrival, page16871 and the emitted `[2803]`. Invoke
   the rendered reply once and require page-free close with exactly
   `podstrekatel_povtor=3.0` added to committed state and no item, owner or
   quest-request delta. Use the actual placed member/slot3 inputs; a
   standalone helper, fallback view, alternate seeded branch or
   evaluated re-open value `4.0` is not the committed close.
3. **Reverse and complete the same-panel route.** Bind the active
   `tg_exit_L3_1.scr` mask from the actual P344 close position and install
   `L3_1_e_L3_2(194,64,3)` by scheduled Approach only. On the reverse
   arrival mask read, exercise one named bounded refusal preserving the
   reached walker, source scene, selection and earned state; restore the
   reader and retry the same Approach without extra travel or reselection.
   Observe exactly one accepted return, no stale L3_2 actor/page and a
   legal ordinary L3_1 step that changes XY. `3.0` and unrelated state
   persist across refusal, return and step. If a direction is unsupported
   under the actual mask/footprint, retain the first unresolved predicate
   and close honestly; do not substitute the diagnostic viewer handoff.

Acceptance is one continuous actual Journey receiver, not three separate
helpers or seeded panels. Retain one joined action/state artifact with
actual entry/XY/steps/mask identities, action boundaries, emitted keys,
declared state snapshots (absent distinct from empty) and source hashes.
Use existing live-owner/STOP/idle-gated production Tk widgets and gate
before root, each action/pump and teardown. No physical input, focus
forcing, capture or native launch; a skip is not acceptance. Use fresh
run paths and focused travel/actor/Journey checks only, including the
retained forward L3_3 contract where touched. Begin each iteration
durably before substantive work. Early review only at achieved outcome,
material invalidation, necessary protected-file change or equivalent
failures without a useful in-plan alternative; immediate safety stops.

No schema, general edge whitelist expansion, second dialogue engine,
native/captured/admitted parity or speculative optimization. This is a
different playable round trip, not the C463 P333 proof tail or a repeat
of the separate C393–C401 viewer harness.

## Handoff

Default records pending early C463 review, verifies and binds the existing
specialist bridge result, verifies `reviews/transitions/RE-C463-to-RE-C464.json`,
aligns STATE at 2606 and activates. Complete and acknowledge the sole C463
reporter from `reviews/archive/RE-C463/reporter-inputs.json` before durable
begin2607. Review: `reviews/review-RE-C463.md`. No user action.
