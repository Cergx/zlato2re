<!-- re-plan {"cycle_id":"RE-C596","revision":2,"status":"active","type":"offline frame-input investigation and consumer verification","global_milestone":"G6","baseline_iteration":2694,"review_baseline":2699,"N":5,"latest_review":"reviews/review-RE-C596-r1.md","cycle_hard_max":10,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-18T04:58:01Z","deadline_utc":"2026-12-18T13:58:01Z","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0,"next_iteration":2700,"review_by_iteration":2704,"card_source":"docs/NIGHT_QUEUE_2026-12-18.md"} -->
# RE-C596 r2/G6 — Which inputs determine a frame?

Continue the [offline night queue](docs/NIGHT_QUEUE_2026-12-18.md), R1–R13.
[Interval review and corrections](reviews/review-RE-C596-r1.md): extend
the same cycle. Five completed reports, **not** five proven consumer links.
Keep the existing hero. STATE owns the sole Current NEXT. No new operator
prompt, driver restart or reporter.

## Target and observable acceptance

Determine which geometry, clock and overlap decisions can be reproduced
from the packaged frame descriptors and which need another input. Retain
profile/action/row/column, source fields, expected and observed differences
and a discriminating control for each finding. A useful negative identifies
the first missing read, competing predictions and the smallest observation
that would distinguish them. A table alone is not a consumer result.

For a claimed producer link follow the actual object/field through its caller
to the movement tick or draw decision. Where supported within the queue,
carry it through the real offline consumer and check observable frame choice,
timing or changed pixels against controls. Keep the current behavior where
input or semantics remain unknown. Report unresolved links as partial, never
as native parity. No inferred order, clipping, mirroring or foot correction.

## Hero first: finish only the missing controls

N07, N14 and N18 reached their recorded boundaries. Do not repeat their
searches. The 3×3 pairs do not bind directions. Withdraw the proposed
53/48 comparison: rt_go is invariant; the tb_go contrast predicts 68/65
at S=0 only if the corresponding entry is actually used. Neither producer
identity nor a native participant key was established.

The board's N03/N04 **data counts are done**. Their consumer conclusions
remain COND. The following r1 acceptance controls were not delivered.
Use only these distinct questions, not another count or a repeat start
for a closed result. Skip any already answered or unavailable control.

1. **N03: would exchanging two layers change a pixel?** Use the separate
   a52e xbows_guns tb_stay cell (0,0) images and descriptor origins from
   `runs/wear-formats-20261218/`, `tools/wear_appearance_report.py` and
   `replay/wear_formats.py`. Compare both pairwise RGBA outputs at shared
   coordinates for armor/elbarms (2/2; 8 overlaps), base/armor (513) and
   weapon/armor (12). State the blend convention. Retain source values,
   coordinates, changed vs unchanged counts, other covering layers and a
   same-order repeat. Control with known differing and identical colours.
   If necessary use a second real cell. Report candidate distinguishing
   pixels, not a five-sheet composite, actual submission or tie-break.
2. **N04: where would row-only and cell reads diverge on a visible layer?**
   Start from the populated run_shield joins in
   `runs/wear-seq-structure-20261218/result.json` (noweapon_thrw and
   onehand_wpn only). Pin one matching action/group, row, differing columns,
   payload bytes after the width byte, IAD entries and actual nontransparent
   sheet samples. Prefer equal rectangles with differing bytes. Contrast a
   repeated row value with the per-column prediction; control with the
   between-row rt_stay_helmet example and constant tb_stay armor. Separate
   missing joins, transparent cells and other coverage. Identify an overlap
   that could distinguish base placement, or the precise gap. No inference
   of a reader, direction, sort or hidden layer from storage.

Retain a useful negative and pivot if these comparisons cannot distinguish
alternatives. Do not spend a start on a status change or on restating r1.

## Conditional work and reserve

- **R11: a negative predecessor never satisfies a dependency.** Reassess
  each dependent claim. Return to N01/N09 only with a new discriminating
  route. N02 semantics and N06.2 sentinel handling need the actual reader;
  N12 **COND(N01)** needs action → profile → record → row including a
  missing-action control, not the known mask table. N13 reading needs N12;
  a bbox mismatch does not identify direction or runtime reflection.
- **N15 COND(N03+N04+N08)**: only with proven pixel-changing ties, order,
  body position and anchor. Logical dimensions are insufficient. Then compare
  one five-sheet a52e cell with and without one layer. **N16b only after
  N15**, using N16a variants: compare repeat and one-item delta against the
  changed rectangle. A same-value LIFE write is not a changed-state control.
- **N17 BLOCKED** until N15 and the required N16a variants are proved.
  Only then use `replay/input_play.py:compose_movement_view`; observe final
  frames across repeats and save switch, cache invalidation, no missing or
  duplicate parts, shifted feet or companion/motion regression. Preserve
  `tests/test_entity_presentation.py` and `tests/test_ground_movement.py`
  controls. Measure extra rendering cost on fixed scenes before adoption.
  No PNG substitutes for acceptance. Native frame and live Viewer checks
  remain LIVE_LATER, never tonight.

When no supported hero path remains, take independent **READY reserve
N19 → N20 → N21**, in order. N18's limited negative is not a prerequisite.

- **N19.** Join l1_3 `door_sklad` to its OPEN/CLOSE triggers, passage and
  graphic source. Use `replay/door_triggers.py` for names and positions,
  `door_layer.py` for collision. Hold scene and camera fixed; compare
  closed/open/closed masks and the actual rendered region in `scene_render.py`.
  Identify a graphic state reader or the first missing link. A changed
  passage does not establish a changed picture or polarity. No temporal
  inference; live confirmation is LIVE_LATER.
- **N20.** For two named persons compare packaged shadow CSX dimensions,
  referenced palette entries and geometry against the matching actions.
  Trace placement before claiming it. Distinguish the ordinary procedural
  ellipse in `_composite_persons` from its pixel-space sprite path. Without
  a consumer report structure only; do not assume the comment is a format.
- **N21.** Follow one saved NPC through script, resource, PAD and CSX for
  two real actions. Contrast `participant_body.py`'s standing demonstration
  with `entity_presentation.py`'s chosen row, crop and anchor. Check what
  reaches a final offline frame at fixed feet, including a repeat. Distinguish
  saved input from supplied heading, PORT_ONLY bucket and bottom-centre
  convention. Name missing orientation/anchor evidence; no transfer to wear.

## Budget, verification and stops

Cycle baseline 2694; **2695–2699 retained**, review baseline 2699.
**N=5**, first possible 2700 after verified revision; review by 2704.
Hard maximum **10 unique starts** including research-only, failed and
interrupted work. N is not a quota. At ten no further extension; close
honestly and reselect only available distinct queue work. Exhaustion ends
the night even if budget remains. Early review only for achieved outcome,
material invalidation, necessary protected change or repeated equivalent
failures without useful in-plan alternatives. Respect immediate safety stops.

Before each start apply ownership, STOP, STATE and workflow gates. Use
`python tools/re_evidence_search.py <query>` and targeted search; check
supersessions. Follow one mechanism through its controls. After two different
controlled methods without signal, record limits and return condition, then
pivot. No repeated setup, starts for paperwork or blind re-pinning. Preserve
failed observations. Use durable begin/finish, concise report, evidence JSON,
factual STATE line, evidence validation and selective commit per card; focused
foreground-free checks only. Keep new diagnostics under `runs/`.

[Single night window](runs/night-2026-12-18/session.json): 2026-12-18
04:58:01Z to **13:58:01Z**, nine hours including reviews. Never extend it.
Stop at deadline, available-card exhaustion or STOP, whichever comes first;
honor pause, safety and unresolved mandatory gates. Preserve pending work.
Zero game sessions and launches, no existing game use, DXWnd, attach,
runtime changes, visible windows, desktop capture/input, legacy access,
external services beyond ordinary OMP, push or off-queue work. Only local
code, packaged inputs, saves and retained runs. Protect immutable sources
and unrelated worktree changes.
