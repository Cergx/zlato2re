<!-- re-plan {"cycle_id":"RE-C595","revision":1,"status":"active","type":"offline investigation and conditional presentation integration","global_milestone":"G6","baseline_iteration":2684,"review_baseline":2684,"N":5,"latest_review":"reviews/review-RE-C594.md","cycle_hard_max":10,"operator_loop_command_required":true,"night_window_hours":9,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0,"next_iteration":2685,"review_by_iteration":2689,"card_source":"docs/NIGHT_QUEUE_2026-12-18.md"} -->
# RE-C595 r1/G6 — Reproducible hero appearance from a save and reliable scene participants

Follow [the operator's night queue](docs/NIGHT_QUEUE_2026-12-18.md), R1–R13,
card controls, return conditions and alternatives. Its C594 preamble describes
the pre-transition state. [Latest review](reviews/review-RE-C594.md). The goal
is a traceable route from worn items to the frame actually drawn, with explicit
limits on what the port can show. A decisive blocked link is useful research,
not acceptance of the downstream behavior.

## Entry, budget and stop

- No work on activation. Require the operator's separate OMP `/loop`, verified
  single ownership, STOP/pause and workflow gates. **Zero game sessions and
  launches**, including existing sessions. No attach, runtime changes, desktop
  activity, live Viewer, external actions, legacy access or off-queue work.
  Use local code, static inputs, saves and retained runs only. Keep protected
  sources immutable and foreign edits untouched. New diagnostics go under `runs/`.
- **R10:** record the first `/loop` launch and absolute deadline. Stop at the
  earliest of nine elapsed hours from that launch, exhaustion of available
  cards or STOP. No reset across reviews, interruptions or cycles. Preserve
  pending work at cutoff; no automatic restart. Normal safety stops still apply.
- Both baselines 2684. First possible start 2685. **N=5**, mandatory mid-night
  review by 2689 before a sixth start. Count every unique begin, including
  failed, interrupted and research-only work. Ten maximum per cycle. N is not
  a quota. Review early only for achieved outcome, material invalidation,
  necessary protected change or repeated equivalent failure with no useful
  alternative. Ordinary reviews, reports and transitions to available queue
  cards within the window need no new grant. Preserve accounting on revisions;
  at ten close honestly and reselect a distinct remaining outcome, never rename
  to evade the ceiling.

## First interval — start order N01 → N09 → N05 → N06/N08

Finish each open evidence chain to a checkable conclusion before switching.
These are card choices, not a quota of queries or parallel workers.

1. **N01 READY.** Reuse `evidence/wear-formats-20261218.json` and
   `runs/wear-formats-20261218/`. Follow the SEQ destination from `sub_4239c0`
   through its owner and indices to the byte read and branch. HAD trailer
   `+0x210/+0x214` is not the matrix. Contrast the helmet's between-row
   changes with constant armor and an actual within-row variation on an
   existing layer. Name the expression and use, or bound the negative.
2. **N09 READY.** Trace the caller's slot into profile selection, comparing
   name-table references and slot flow. Join `replay/wear_slots.py` to the
   saved worn owner (`replay/hero_card.py`, `hero_items.py`), not the bag.
   Compare the same weapon worn vs carried, or specify the missing save.
3. **N05 READY.** Explain or delimit the one containment exception against
   the other 3010 and matched profile/action rows. Naming it is insufficient.
4. **N06 part 1 and N08 READY.** Characterize degenerate IAD points against
   ordinary and valid negative coordinates; measure frame, visible bounds and
   bottom across rows/actions. Report spread, not a fitted anchor. N06 part 2
   requires N01 and actual consumer treatment, not a sentinel inferred from data.

## Branches and acceptance

- READY permits data work, not an unobserved consumer conclusion. **R11:** a
  negative predecessor proves no prerequisite. Re-evaluate each dependent
  card; keep only independently supported portions. After two genuinely
  different controlled methods without signal, record scope, controls, unknown
  and return condition, then take another available route. No claim of absence.
- N01 gates N02 semantics, N03 equal-value ordering and N12 action/frame
  selection. N03 gates N04 base placement. Without a reader, N02 may tabulate
  values and N13 may test mirror geometry only; N13 row reading needs N01/N12.
  N07 trailer comparisons and N14 timing provenance are independent. Matching
  numbers or loader order cannot establish a shared producer or draw order.
- N10 save-side contract is READY even if N09 stalls. Test actual save slices,
  provenance, absent fields and explicit refusal of unknown groups. No inferred
  active slot. N11 requires N10 and distinct save/profile identities. N16a needs
  N10+N11: compare identical manifests, one changed item within profile and
  separately a weapon-profile switch. Keep a52e and 52ab distinct.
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
