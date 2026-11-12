<!-- re-plan {"cycle_id":"RE-C218","revision":1,"status":"active","type":"bounded read-only speaker route planning consumed by ordinary walking and offered interaction","global_milestone":"G2","baseline_iteration":1959,"review_baseline":1959,"N":4,"latest_review":"reviews/review-RE-C217-r1.md"} -->

# RE-C218 r1 — Packaged-speaker routes feed ordinary walking

## Outcome and accounting

Add a PORT_ONLY `route <speaker-id>` to the existing --walk terminal. From the
CURRENT walker anchor, return an explicit bounded cardinal route to a position
where unchanged ordinary open would select exactly that packaged speaker. Print
existing executable `walk dx dy [count]` commands; the player chooses whether to
execute them. This replaces external geometry inspection/BFS/hardcoded approach
in the consumer, not native navigation, AI or movement/admission semantics.

G2; baseline/review1959; N4 permits1960–1963; next1960, review by1963/before1964;
cycle0/10. Begin only after verified C217 close/activation and ONE verified
acknowledged C217 reporter. C217 CLOSED PARTIAL at3/10; freeze its four original
criteria and artifacts. No C217 cardinal/glyph/type/pin/proof finalizer.

## Concrete reuse and required inputs

- replay/placed_terminal.py walk_scene/walker/walk_nearest/walk_step/walk_run,
  existing speakers/listing, ordinary open, travel, Restart and reply dispatch.
- replay/scene_render.py Player.STEP=12 and blocked(x,y) are the sole candidate
  footprint authority. Cardinal edges avoid diagonal axis-slide ambiguity. Keep
  the start's pixel residue modulo STEP; never snap to packaged12x9 speaker cells.
- Existing packaged level_inhabitants rows and nearest_placed_person with unchanged
  max_distance=6/tie refusal. A goal must select the exact requested speaker,
  not merely be within6 of it while another speaker wins. Reuse already loaded
  scene/rows; no new loader/cache/native occupancy or copied resource inputs.
- Existing driver-side path helper is a lead, not product/native authority.
  Inspect concrete read-only legacy leads if relevant; do not execute that tree.
- tests/test_placed_terminal.py behavior conventions and replay/README.md. Source
  resolution through host_paths, existing supported scenes/starts only.

## Dependent work and fixed contract

1. **Geometry producer and planner together.** Durable begin first. Exact
   case-sensitive speaker-id comes from actual current-level speakers output;
   refuse absent/ambiguous IDs, disabled walk, malformed/extra args and open page
   before search/mutation. Already at an unambiguous goal returns explicit zero
   steps, not an empty/fake error. A blocked start refuses; never fabricate entry.
   Deterministic breadth-first search on four cardinal12px edges, fixed ordering,
   with at most65536 visited anchors. blocked guards frame/void at every candidate.
   Exhausted frontier means no route under this port footprint; reaching the cap
   means SEARCH LIMIT, not impossible/native-unreachable. Do not change cap or
   admission silently to force a named route. Local method repair is in scope.
2. **Public consumer in the same implementation.** Build the entire body before
   writing. Include level, source XY, exact speaker identity/packaged coordinates,
   endpoint XY, step count and PORT_ONLY/footprint-only limit. Coalesce equal
   cardinal runs into existing walk commands of count<=256; preserve exact order,
   omission/single-step behavior. Planning never calls Player.step, alters live XY,
   replaces Player/scene, changes session/source/cache/files, opens or travels.
   Endpoint uses unchanged nearest selection. Update help/README. One focused
   behavior regression for uncertain obstacle detour/goal tie/lattice or cap
   classification; do not write text/wiring/count-only tests.
3. **Intended-consumer integration, not fixtures.** A fresh held production main
   --walk l10_1: extract commander ID from speakers, request route, parse emitted
   walk commands and execute them through stdin without external XY/path queries,
   open/choose offered owner reward, dismiss/close, exact supported travel to l10_2.
   Extract P543 ID from destination speakers, route from actual packaged entry,
   consume commands, open/offered paired transfer, publicly observe995/sword1 and
   recipient5; move/re-route and nonpaying reentry must not duplicate debit.
   Travel back on the supported edge, route commander/open/offered continuation;
   Restart page-free, new route/approach/offered play, Quit/EOF. No checkpoint
   writer/reader or inherited fault campaign. Required target is existing reachable
   P543, not blocked P72/l2 return. If route is disproved within the fixed cap,
   report that actual bound and review honestly rather than bypassing it.
4. **Finite evidence declared before acquisition.** One compact current-cycle
   observer/declaration/reader set, not copied C215 canonical files or historical
   child fault scaffolding. Retain actual startup/stdin/stdout/stderr with physical
   byte spans through Quit/EOF, argv/cwd/PID/exit, current prelaunch relevant pins,
   finite source/session/movement/file population and Player/scene identities.
   Assert every route/read/refusal preserves that projection and every adjacency;
   join emitted commands to actual input, sum step/XY transitions and exact final
   nearest identity. Guard types/key sets/successors before indexing. Targeted
   wrong endpoint, missing route segment and route-mutates-state controls must
   bite their named observing predicates without a harness crash. No broad matrix,
   generic framework or field-sized reacquisition ladder. Counts are not verdicts.

## Observable acceptance

1. Public route uses current source footprint/lattice, deterministic bounded
   cardinal search and unchanged exact-speaker nearest goal; zero path, invalid/
   unknown/open-page/no-walk, frontier exhaustion and cap remain distinct.
2. Complete route/refusal body is prepared before publication and every actual
   read/refusal preserves the predeclared live state/files and object identities.
   Display is read-only; executing printed walks remains explicit and ordinary.
3. Actual main obtains identities/routes from displayed output, executes those
   exact commands, earns commander/P543 paired transfer, returns and continues
   fresh after Restart without external pathfinding/teleport/radius exceptions.
4. Current finite before-launch declaration, complete physical consumer joins and
   safe non-vacuous observing checks establish1–3 at this scope; small named
   controls fail cleanly. No old cycle's acceptance is promoted retrospectively.

## Boundaries and review gates

BACKGROUND ONLY; desktop terminally paused: no Tk/game/DXWnd/focus/input/capture/
native memory/debugger/audio or renewed desktop attempts. Resolve roots via
host_paths; verify each mutation inside project_root/outside immutable roots.
New run directories only; no game copies/resource swaps/external cleanup.

This deliberately port-only read-only pathfinder is NEW scope; C217's prohibition
continues to apply to its frozen work. No auto-walk command, native navigation/
occupancy/AI, world/entity simulation, camera/rendering, saved XY/profile/schema,
commerce/equipment/combat/quest engine, l2 landing/P72 hunt or old proof finalizer.
Do not claim native semantics from BFS or an optimization from fewer stdin lines.
Optimization UNMEASURED unless a like-for-like measured baseline is retained.

Review by1963/before1964, or early on achieved outcome/material route invalidation/
protected-file need/repeated equivalent failure with no useful in-plan alternative.
N is maximum, not quota; group source/planner/CLI/consumer work, not one query per
start. All failed/interrupted starts count, hard10. No new driver/user approval
gate/accounting reset/renamed missing edge. No user-only prerequisite.
UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled. STOP/mode/pause/owner/
roles unchanged; only operator clears STOP; project_complete:false.

Parent verifies bridge and reviews/transitions/RE-C217-r1-to-RE-C218.receipt.json,
aligns compact sole factual NEXT preserving Iteration1959/history/lessons,
activates NOT revises, then ONE verified acknowledged closed-C217 reporter with
fresh parent recorded_utc before1960. No C218 substantive start in this review.
