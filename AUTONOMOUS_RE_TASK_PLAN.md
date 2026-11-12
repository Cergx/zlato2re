<!-- re-plan {"cycle_id":"RE-C217","revision":1,"status":"active","type":"read-only local footprint map through ordinary walking and offered interaction","global_milestone":"G2","baseline_iteration":1956,"review_baseline":1956,"N":3,"latest_review":"reviews/review-RE-C216-r1.md"} -->

# RE-C217 r1 — Local navigation map for the ordinary walker

## Outcome and accounting

Expose a fixed bounded `map` command in the existing --walk terminal. A player
can see which nearby candidate anchors the CURRENT Player footprint accepts,
choose an actual direction and approach a packaged speaker without external XY
inspection. This is PORT_ONLY navigation usability, not native collision or a
pathfinder. A plain textual surface remains background-safe while desktop is paused.

G2; baseline/review1956; N3 permits1957–1959; next1957, review by1959/before1960;
cycle0/10. Start only after verified C216 close/activation and ONE verified
acknowledged C216 reporter. C216 CLOSED PARTIAL at3/10; freeze its original four
criteria/artifacts. No repeat-walk/Restart/proof finalizer under this new ID.

## Concrete reuse and required inputs

- `replay/placed_terminal.py`: walk_scene/walker/walk_status/walk_nearest,
  walk_step/walk_run, ordinary run/help, existing speakers/open/dismiss/restart.
  `speakers` already lists packaged identities/positions; do not duplicate it with
  a second discovery subsystem or offer remote speaker selection.
- `replay/scene_render.py`: Player.STEP=12, blocked(x,y) checks sprite footprint
  against frame/decoded void; step processes X then Y and may slide diagonally.
  Reuse this exact authority, not center-cell masks or guessed BLK walkability.
- Current map inputs are the already loaded scene geometry and live walker XY.
  No new archive loader, resource copy, native capture, checkpoint profile or cache.
  Consult concrete read-only legacy leads first only if related code can shorten
  implementation; it cannot establish semantics for this deliberately port UI.
- `tests/test_placed_terminal.py` behavioral conventions and `replay/README.md`
  user contract. Existing l10_1 commander and l2_2_1 Zemfira starts are supported.

## Fixed display contract and dependent milestones

1. **Bind geometry and implement the public surface together.** Durable begin
   first. `map` takes NO arguments and is --walk-only. Fixed13 columns x13 rows,
   indices i,j=-6..6 around current anchor (x,y); sample pixel positions
   (x+i*Player.STEP,y+j*Player.STEP), columns increasing X, rows increasing Y.
   Header prints level, center pixel XY, step, axis direction and PORT_ONLY label;
   do not label these indices as packaged12x9 speaker cells. `#` = blocked by
   existing Player.blocked at that candidate anchor, `.` = accepted footprint,
   `@` = current player at center. Header separately reports center blocked state
   so @ never conceals a blocked start. Include legend and existing nearest status.
   No speaker overlays/rounding and no native image/occupancy parity claim.
2. **Read-only bounded correctness.** Prepare the complete body before writing;
   malformed/extra-argument/no-walk/read failure refuses without partial map or
   movement/session/file mutation. Open-page map is allowed and preserves page.
   Off-frame samples use blocked's existing frame guard, never unsafe void indexing.
   Repeated identical state produces identical body. Do not call Player.step,
   replace Player/scene, install state, open/travel or mutate a cache to draw a map.
   Update help/README. One behavioral regression for uncertain coordinate/footprint
   or open-page preservation edges; no wording/wiring/source-text tests.
3. **Use actual displayed output in intended consumer.** One fresh held production
   main --walk at a supported start: map/status while page-free, select at least
   one real adjacent cardinal step from map output, map again with exact shifted
   center, approach/open packaged nearest, extract and execute one offered reply,
   map on the open page unchanged, dismiss, Restart/map at original outside start,
   fresh approach/offered play and Quit/EOF. Include a reachable frame/void edge:
   displayed adjacent blocked anchor must refuse the corresponding SINGLE step
   with unchanged XY/map; then a displayed clear cardinal alternative must move.
   Pick that reachable location using current supported geometry/ordinary steps,
   not teleport, direct live XY edits, new radius or fabricated collision.
   Group it into the same route where possible; no checkpoint reader/fault campaign.

## Observable acceptance — this cycle's finite scope

1. Actual `map` CLI body has the declared13x13 orientation/center/legend and every
   glyph matches the exact live Player.blocked sample. Header nearest agrees with
   current walk_status; keep squared12px sampling distinct from12x9 speaker units.
2. Every actual map/read/refusal preserves the independently declared finite live
   movement/session/source/file projection and Player/scene identities. Adjacent
   clear/blocked SINGLE movement agrees with the displayed candidate. No claim
   that a diagonal clear final anchor guarantees axis-order reachability.
3. Actual held main consumes map output to move and reach offered dialogue,
   displays on the open page, Restart resets and fresh play continues. Source-
   supported footprint view, not BFS/pathfinding/admission/native world simulation.
4. Retain raw startup/stdin/stdout/stderr, per-command/Quit/EOF spans, actual
   argv/cwd/PID/exit and before-launch relevant inputs/pins. Declare the finite
   model/source/path population once before acquisition, guard required types/
   key sets/successors before indexing, assert EVERY actual map/read/refusal and
   adjacency, and compare physical decoded map body to live sample observations.
   A wrong orientation, shifted center or inverted blocked glyph must fail an
   observing check. A small targeted check suffices; no generic verifier framework,
   historical harness copy, broad fault matrix or field-sized proof rerun ladder.

## Boundaries and decision gates

BACKGROUND ONLY; desktop terminally paused: no Tk/game/DXWnd/focus/input/capture/
native memory/debugger/audio or renewed desktop attempts. Resolve roots through
host_paths; verify every mutation inside project_root/outside immutable roots.
New run directories only; no game copy/resource swap/external cleanup. Existing
movement/nearest/slide/travel/save/load/admission policies unchanged.

No pathfinder/auto-walk/teleport, native collision/occupancy/AI, camera/rendering,
map image extraction, saved XY/profile/schema expansion, commerce/equipment/combat/
quest engine, l2 landing/P72 route hunt, old C216/C215 proof or acceptance promotion.
Map sampling is169 bounded blocked queries per request; no performance claim.
Measure only if claiming optimization; otherwise UNMEASURED.

Review by1959/before1960, or early on achieved outcome/material route invalidation/
protected-file need/repeated equivalent failures with no useful in-plan alternative.
N is a maximum, not quota; local source/harness fixes need no separate review/start.
All failed/interrupted starts count; hard10. No new driver/user gate, accounting
reset or renamed unresolved outcome. No user-only prerequisite. UA-C023-ATTACH
optional/deferred; UA-OMO-VERSION fulfilled. STOP/mode/pause/owner/roles unchanged;
only operator clears STOP; project_complete:false.

Parent verifies bridge and reviews/transitions/RE-C216-r1-to-RE-C217.receipt.json,
aligns compact sole factual NEXT preserving Iteration1956/history/lessons, activates
NOT revises, then ONE verified acknowledged closed-C216 reporter with fresh parent
recorded_utc before1957. No C217 substantive start in this review.
