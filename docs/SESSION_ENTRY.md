# Session entry point (2026-12-15) — start here for autonomous RE

Read in order: this file → `AUTONOMOUS_RE_STATE.md` (compact, 25KB) →
`docs/RE_TASKS.md` board (live rows) → subsystem detail as needed.

## Rules that bite

- Dates: system date is 2026-12-15. Use system date for every new artifact
  (evidence filenames were renamed 20261216→20261215 on 2026-12-15).
- Perf baseline: placed_terminal suite **62.4s** (Dec15, after memoization
  8a6e014d3a). The old "496s" figure is retired/unattributed (ff485508d7) —
  never cite it. Prior measured closure: 84.8s Dec13 (551386ef3).
- Floors: tests/run_all.py FLOORS audited 2026-12-15 — every test file has
  a floor; a missing floor fails the battery by design.
- STATE is compact by design; cycle history lives in
  `docs/archive/STATE_cycle_history_to_2026-12-15.md` (verbatim) and
  `docs/AUTONOMOUS_RE_STATE_HISTORY.md`. Do not re-inflate STATE.

## Current priorities (roadmap = docs/GLOBAL_AUDIT_2026-12-13.md)

P0 closed/partial: 0x100 draws formally closed (ebd7d8364a); magic cast
debit+tick live-verified + contained cast join
(`magic_cost.resolve_cast`), per-spell viewer scenario remains.
Training port exists (stat_training); consumer waits scoping (mode-0
unreachable natively; bonus block unpersisted). P1: AC/resist/crit
getters ported (hero_card); perf closed. P2 breadth: walk-edge
admissions + merchant census complete (state verified 2026-12-15).
Pathfind/LOS integration closed 2026-12-15 (ground_routes.plan runs
native twin; see docs/INTEGRATION_AUDIT_2026-12-15.md addendum).

## Integration state (detail: docs/INTEGRATION_AUDIT_2026-12-15.md)

Wired: ground movement (viewer via native twin adapter in
ground_routes.plan; terminal via its own mask-walk), trade
(placed_terminal via trade_snapshot/trade_price), merchant generation
(save_merchant path), 0x100 stages inside alt_factor composition,
pathfind/pathcost/los (via ground_routes.plan + ai_arm ff28).
Test/demo-only: ai_arm+combat_sim (PORT_ONLY demo trigger +
scenario_demo), magic_cost.resolve_cast (contained join, no scenario
consumer yet). Biggest gap: no executable native-flow battle scenario
(combat remains demo-triggered).

## Entry points

- Viewer: `python -m replay.input_play --play` (calculated L1_3),
  `--play rl_5` (measured movement).
- Terminal: `python -m replay.placed_terminal` (foreground-free).
- Battery: `python tests/run_all.py` (log runs/test-battery/latest.log;
  rerun failures with `--rerun-failed`).
- Reuse of past results: `python tools/re_evidence_search.py <query>` searches
  evidence/ in one pass (~1 s, no cache) with exact JSON field paths, address
  spellings and Cyrillic normalized, and status/supersession tags; `--context N`
  adds neighbouring fields, `--files` lists files. Run it before starting a new
  investigation; it is a search aid, it never decides which record wins.
- Architecture: docs/COMMAND_ARCH_MAP.md (EXE↔Client↔Server command flow).
- Board: docs/RE_TASKS.md. Evidence: evidence/ (validator-gated).
