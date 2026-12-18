<!-- re-plan {"cycle_id":"RE-C596","revision":1,"status":"active","type":"offline frame-input investigation and consumer verification","global_milestone":"G6","baseline_iteration":2694,"review_baseline":2694,"N":5,"latest_review":"reviews/review-RE-C595.md","cycle_hard_max":10,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-18T04:58:01Z","deadline_utc":"2026-12-18T13:58:01Z","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0,"next_iteration":2695,"review_by_iteration":2699,"card_source":"docs/NIGHT_QUEUE_2026-12-18.md"} -->
# RE-C596 r1/G6 — Which inputs determine a frame?

Continue the [offline night queue](docs/NIGHT_QUEUE_2026-12-18.md), R1–R13.
[Latest review](reviews/review-RE-C595.md): C595 closed partial. Do not
repeat its save lookup or treat a resource manifest as a rendered frame.
STATE owns the sole Current NEXT. No new operator prompt or driver restart.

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

## First eligible work, in order

1. **N07 READY.** Use `replay/wear_formats.py:parse_had/had_blocks`, N01's
   `evidence/wear-had-trailer-seq-20261218.json` and the existing wear-formats
   diagnostics. For all seven profiles compare h2 entries with actual sheet
   dimensions (contrast logical cells) and compare the ordered signed pairs
   of each nine-entry trailer. Distinguish action count, variable row count
   and trailer count. Separate the second argument's trailer from the SEQ
   matrix. Identical pairs alone do not prove a direction lookup.
2. **N14 READY**, independent of N01/N13. Trace the HAD +8 word and +40/+44
   floats for 0x10 and 0x20 in all seven profiles and a contrasting action
   such as tb_stay. Reuse `evidence/wear-formats-20261218.json:timing_bridge`
   and `evidence/npc-profile-source-20261217.json`. Compare with the actual
   movement entry (+0x170/+0x16c), its producer and `S + word0 − 17` tick.
   Distinguish hero from NPC, file offsets from object offsets and the 82/85
   contrast from shared floats. Show common source, counterexample or only
   value agreement; do not infer a shared producer from matching numbers.
3. **N03 data only; ordering COND(N01 reader).** Use the a52e tb_stay
   cell in `runs/wear-formats-20261218/wear-formats.json`. Contrast equal-2
   armor/elbarms overlap (8 pixels reported) against base/armor (513).
   Identify where both opaque samples would actually give different output
   on reversal, versus overlap without a visible difference. Retain positions
   and values, not a guessed composite. Loader order is not tie resolution.
4. **N04 independent data only; body placement COND(N03), indexing COND
   on a reader.** Compare row-only versus cell predictions at real differing
   columns of run_shield with matching IAD data. Control with between-row
   variation in rt_stay_helmet and constant tb_stay armor. Separate header
   width from payload and missing layers from empty cells. Record which
   conflicts would distinguish body placement; no list insertion or row mode
   from frequency. Skip redundant work if no new discrimination is possible.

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
- When the primary route is unavailable, take independent **READY reserve
  N18 → N19 → N20 → N21** in order within budget. Trace original depth key
  and equal-foot tie before changing `scene_render.py`; compare l1_3 store
  door frames with OPEN/CLOSE passage masks, not temporal correlation;
  compare shadow structure and placement for two actors; contrast one saved
  NPC's row and anchor across two actions via `participant_body.py` and
  `entity_presentation.py`. Do not transfer hero rules to NPCs. Without a
  consumer keep only structure. Live door confirmation is LIVE_LATER.

## Budget, verification and stops

Both baselines 2694. **N=5**, first possible 2695 after activation and C595
report acknowledgement, review by 2699. Hard maximum **10 unique starts**
including research-only, failed and interrupted work. N is not a quota. At
five review before continuing; at ten close honestly and reselect only
available distinct queue work. Early review only for achieved outcome,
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
