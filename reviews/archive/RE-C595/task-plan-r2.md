<!-- re-plan {"cycle_id":"RE-C595","revision":2,"status":"active","type":"offline investigation and conditional presentation integration","global_milestone":"G6","baseline_iteration":2684,"review_baseline":2689,"N":5,"latest_review":"reviews/review-RE-C595-r1.md","cycle_hard_max":10,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-18T04:58:01Z","deadline_utc":"2026-12-18T13:58:01Z","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0,"next_iteration":2690,"review_by_iteration":2694,"card_source":"docs/NIGHT_QUEUE_2026-12-18.md"} -->
# RE-C595 r2/G6 — Reproducible hero appearance from a save and reliable scene participants

[Interval review](reviews/review-RE-C595-r1.md): **extend_budget**, same
outcome and [night queue](docs/NIGHT_QUEUE_2026-12-18.md), R1–R13. The goal
is a traceable route from worn items to the frame actually drawn. Distinguish
a tested resource contract, a proven composition and production Viewer
acceptance. Do not silently substitute one for another.

## Entry, budget and stop

- The operator started the single offline `/loop` window at 04:58:01 UTC.
  Keep [its record](runs/night-2026-12-18/session.json). Stop at **2026-12-18
  13:58:01 UTC**, available-card exhaustion or STOP, whichever comes first.
  Preserve pending work; no clock reset or automatic restart. Respect pause,
  ownership, safety and workflow gates. No new grant for ordinary queue work.
- **Zero game sessions and launches**, including existing sessions. No DXWnd,
  attach, runtime changes, visible windows, desktop capture/input, live Viewer,
  legacy access, external actions, push or off-queue work. Only local code,
  static inputs, saves and retained runs. Keep protected inputs immutable and
  foreign edits untouched. New diagnostics go under `runs/`.
- Cycle baseline 2684. Keep starts and reports 2685–2689 (N01, N09, N05,
  N06.1, N08). Review baseline 2689; **N=5**, next possible 2690, review by
  2694. Count every start including failed, interrupted and research-only work.
  N is not a quota. At ten total, close honestly and select a distinct
  available outcome within the queue and original window, never rename to
  escape the ceiling. Review early only for achieved outcome, material
  invalidation, necessary protected change or repeated equivalent failure
  with no useful alternative. No per-query or per-obstacle review.

## Remaining interval — take the first eligible card, at most five starts

1. **N10 P0 READY, save side.** Resolve the N09 contradiction as part of this
   contract. `evidence/wear-appearance-20261218.json` and the retained
   `runs/wear-formats-20261218/wear-formats.json` contradict the hand-group
   zero. Reconcile all 88 slotted and 43 unslotted names against normalized
   `wear/<profile>/<kind>/<group>/…` paths, retaining all placements and
   mismatches. Reuse `tools/wear_appearance_report.py:worn_table/group_census`,
   `replay/wear_slots.py`, `hero_card.py` and `hero_items.py`. Require
   Arbalet_platina under xbows_guns/weapon and Bow_derevo under bows/weapon
   as positive controls; contrast slotless armor. Explicitly supersede the
   false negative; do not assume why it happened or infer an active selector.
   Test real a52e slot1 group-2 slices: all ten rows, UID → tech → group →
   candidate standing resources with source for each field. Exclude bag
   records, mark absent fields and explicitly refuse unsupported mappings
   (including RNG_1_10_2 and BRL_1_01_3). No silent loss or guessed profile.
2. **N02 P0 READY for data only; semantics COND(N01 reader).** Tabulate
   file × layer × action value sets; contrast 0/1/2 for the same layer,
   stating missing comparisons. Separate header width from payload and
   mixed-column run_shield from between-row helmet variation. No hidden,
   variant, offset or rank interpretation from correlation.
3. **N11 P1 COND(N10)** then **N16a P1 COND(N10+N11)** take priority when
   supported. Compare distinct save identities (a52e ≠ 52ab), CBW, BOW and
   a third profile where available. Resource names alone are not save
   controls. Give exact missing-save criteria if necessary. Only on a
   supported manifest compare identical variants, one changed item within
   profile and separately bows → xbows_guns using `replay/save_editor.py`.
   Report every changed layer; no tuning. No native active-profile claim.
4. Fill remaining places in order: **N13 P1 READY geometry only** (test
   `x ↔ frame_w−x−w` across profiles with symmetric and asymmetric rows;
   reading COND on N01/N12), **N07 P1 READY** (compare all seven HAD h2
   sizes and nine-entry trailers; matching coordinates do not prove direction),
   **N14 P1 READY** (trace HAD timing vs movement producer using 0x10,
   0x20 and another action; number equality is not provenance). Thus if
   N11/N16a stay unavailable the five are N10, N02, N13, N07, N14.
   Do not consume a start just to repeat a known blocked dependency.

## Branches and acceptance

- READY permits data work, not an unobserved consumer conclusion. **R11:** a
  negative predecessor proves no prerequisite. Re-evaluate each dependent
  card; keep only independently supported portions. After two genuinely
  different controlled methods without signal, record scope, controls, unknown
  and return condition, then take another available route. No claim of absence.
- N01 found a writer, not a reader. **COND:** N03 equal-value ordering,
  N06.2 sentinel handling and N12 action/frame selection need that consumer;
  N04 body placement needs N03. Loader order is not draw order. Only new
  discriminating evidence justifies returning. N08 measured logical cell
  dimensions and variable visible margins, not native foot registration.
- N15 only after N03+N04+N08 prove order including pixel-changing ties, body
  position and anchor. Compare one cell with and without a layer. N16b needs
  that composite and the N16a variants: measure unchanged and changed pixel
  regions against the layer rectangle. Report contradictions; do not tune.
- **N17 BLOCKED until N15 and N16a are proved.** Then integrate only supported
  inputs in `replay/input_play.py:compose_movement_view`. Observe final frames
  on repeat and save switch (cache invalidation), no missing or doubled parts,
  foot shift or companion/motion regression. Use focused offline checks including
  `tests/test_entity_presentation.py` and `tests/test_ground_movement.py`.
  Keep the existing hero when prerequisites are unresolved. A PNG or manifest
  is not consumer verification. Measure extra rendering cost on fixed scenes.
- If the main route blocks, use independent READY reserve N18 → N19 → N20 →
  N21: depth key with equal-foot tie, door frame vs passage masks, shadow
  placement for two actors, NPC row/anchor across two actions. Do not change
  sorting without a proven key. Keep NPC and hero sources distinct. Native
  ordering/mirroring, composite and door comparisons and live Viewer acceptance
  are LIVE_LATER; revisit only with new evidence or suitable future authority.
  No live work tonight and no parity claim from offline checks.

Before each card use `python tools/re_evidence_search.py <query>` and targeted
search; distinguish current, withdrawn and historical negatives. One mechanism,
one concise outcome, evidence JSON when needed and one selective commit per
card. Preserve controls and failed attempts; no blind re-pinning. Use normal
begin/finish and owner-only STATE/NEXT and plan accounting, not card edits to
those files. Report the actual reached consumer or the first missing proof;
carry available choices and the original deadline into review.
