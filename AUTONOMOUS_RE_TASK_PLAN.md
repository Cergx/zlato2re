<!-- re-plan {"cycle_id":"RE-C596","revision":3,"status":"active","type":"offline frame-input investigation and consumer verification","global_milestone":"G6","baseline_iteration":2694,"review_baseline":2703,"N":1,"latest_review":"reviews/review-RE-C596-r2.md","cycle_hard_max":10,"operator_loop_command_required":true,"night_window_hours":9,"started_utc":"2026-12-18T04:58:01Z","deadline_utc":"2026-12-18T13:58:01Z","authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0,"next_iteration":2704,"review_by_iteration":2704,"card_source":"docs/NIGHT_QUEUE_2026-12-18.md"} -->
# RE-C596 r3/G6 — Which inputs determine a frame?

[Interval review](reviews/review-RE-C596-r2.md) · [night queue](docs/NIGHT_QUEUE_2026-12-18.md)
R1–R13. Same outcome, one remaining start. **N20 is still READY**:
2702 compared a base and helmet in wear.pak, not two characters in
persons.pak. Resolve that distinction, not another wear count. STATE owns
the sole Current NEXT. No new launch, driver restart or reporter.

## N20 — what supplies the shadow under two known NPCs?

1. Start with the [saved child bindings](evidence/skirmish-appearance-20261218.json)
   and [PAD observations](evidence/npc-anchor-orientation-20261218.json).
   Follow each child's own script to l0.p1044_zemfira and l0.m14_ghost_guard.
   In **persons.pak**, join each family's shadows/tb_stay.csx to its own
   animation/tb_stay.csx and PAD. Contrast tb_go where present. Retain
   actual member paths, hashes and measurements per family/action. Name
   any missing member; use a different verified person if needed, not
   another item. No silent fallbacks.
2. With `replay/csx.py` separate allocated palette slots, referenced
   indices/counts, fill and decoded alpha. Test the “three entries” comment
   against each. Use `replay/scene_render.py:pad_record` and the matching
   animation as a positive geometry control. Compare shadow dimensions with
   both the exact animation grid and the same row/column counts at another
   cell size. Where divisible, examine occupied cells and boundary evidence
   against a displaced partition. Distinguish an incompatible grid from a
   compatible but unproved one. Irregular marks do not rule out a grid.
3. **Observe the port, offline.** Hold scene, decoded standing sprite,
   feet and background fixed away from clipping. Exercise `_composite_persons`
   for an ordinary resolved person and for the same `_pixel_space` body.
   Verify the actual body crop is identical on both paths; do not compare
   different default rows. Compare each output to body-only and to the
   ellipse-then-body prediction. Retain repeat equality and distinguishing
   uncovered near-foot pixels for both persons, or the exact obstruction.
   `tests/test_person_placement.py` toggles the entire person; that alone
   cannot isolate the ellipse. Reuse `participant_body.py` and the normal
   `compose_movement_view` participant path where applicable. No Tk.

Accept structural findings for the two named persons and observed port
behavior separately. Only a source-to-draw trace binding action, shadow
selection, crop and placement supports native placement. Without that
consumer stop at structure and state the missing read. No native parity,
heuristic shadow replacement, anchor shift, order change or performance
claim. Measure any extra render cost on fixed scenes before adoption.

## Deferred dependencies

Keep the existing hero. N19 has a graphic-state gap, not proof of no
visual change. N21 has candidate PAD coordinates, not a native anchor or
heading map. Do not repeat N03/N04 counts. R11: a negative predecessor
never satisfies a dependency. N02 semantics, N06.2 and N12 require the
N01 reader; N13 reading requires N12. N15 remains COND on proven N03
order and pixel-changing ties, N04 body position and N08 coordinate
binding. N16b follows N15. N17 remains BLOCKED until N15 and the required
N16a variants are proven. No composite, save switch or LIVE_LATER work.

## Budget, verification and stops

Cycle baseline 2694; **2695–2703 retained**, review baseline 2703.
**N=1**, only 2704 after verified revision; mandatory close review then.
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
