<!-- re-plan {"cycle_id":"RE-C216","revision":1,"status":"active","type":"bounded repeat walking through ordinary spatial transfer and return","global_milestone":"G2","baseline_iteration":1953,"review_baseline":1953,"N":3,"latest_review":"reviews/review-RE-C215-r4.md"} -->

# RE-C216 r1 — Bounded repeat walking in the playable terminal

## Coherent outcome and accounting

Add optional repetition to the existing ordinary `walk <dx> <dy> [count]` command.
This is explicitly PORT_ONLY debug usability, not native pathfinding/collision/AI.
Use it in actual production main for commander reward→l10_2→P543 paired item
transfer→commander return→Restart/fresh play. Remove repeated stdin hand-driving
for straight segments without teleportation, changed admission or movement rules.

G2; baseline/review1953; N3 permits1954–1956, next1954, review by1956/before1957;
cycle0/10. N is a maximum, not a quota. Start only after verified C215 closure/
activation and ONE verified acknowledged C215 reporter. C215 CLOSED PARTIAL at
10/10; original1/2 exercised supported,3/4 partial. Freeze all its artifacts and
verdicts. No C215/C209 proof finalizer or retrospective acceptance under C216.

## Required reuse and measured baseline

- replay/placed_terminal.py walk_step, run's walk parser, walk_status/nearest/open,
  walk_travel/restart and existing main/help. Parser currently reads only first
  two numeric arguments and ignores trailing tokens. No count contract exists.
- replay/scene_render.py Player.STEP/blocked/step: same Player instance; x-axis
  then y-axis; a diagonal may slide on one axis. Footprint/frame/void only, NOT
  native collision. A fully blocked step returns an empty movement list.
- Existing tests/test_placed_terminal.py movement/ordinary-run conventions;
  replay/README.md actual CLI documentation. Read-only legacy leads first only
  if concrete related implementation is useful; native/current contracts prevail.
- evidence/product-iteration-1928.json: exercised l10_1 commander owner812/1000+
  532/1, exact outward entry312,2493; P543(158,283) approach132 right+5 down;
  offered7742 produces7750/owner995/recipient5; return commander7807/7628→7631.
  Writer237 commands/resumed216 are baseline protocol counts, NOT timing evidence.
  Reuse only known source-supported entries/placements/choices, not old harness bugs.

## Dependent milestones — normally three, not a quota

1. **Bind and implement the consumer contract together.** Durable begin first.
   Observe ordinary `walk 1 0 4` currently moving only once; existing source is
   also explicit reproduction. Decide one count limit (256 requested steps) and
   exact grammar: exactly dx/dy plus optional decimal count1..256; dx/dy in
   -1,0,1 and nonzero direction. Omitted count retains existing one-step output/
   behavior; explicit count1 is equivalent in movement. Validate everything BEFORE
   any move; malformed/extra tokens/zero/negative/over-limit/no-walk/open-page
   refuse with unchanged state. Reuse existing methods, no new movement authority.
   Update consumer docs and only genuine behavioral regressions needed.
2. **Preserve movement and honest stop semantics.** Execute actual Player.step
   repeatedly on the SAME live Player; stop at first completely blocked attempt
   or requested count. Never multiply delta, jump XY, replace Player or alter
   footprint/slide/nearest policy. A partially sliding diagonal is one successful
   requested step. Report completed/requested and final status for explicit batch;
   when some steps moved then blocked, say stopped/partial, NEVER state unchanged.
   Zero movement may use the existing unchanged refusal. No auto-open/travel or
   shortest-path claim. Prove batched sequence/final XY equals individual steps
   stopped at the same first block, including axis slide, first-block and midway
   block. Group finite observer/predicates BEFORE joined acquisition; local fixes
   need no strategic round trip or separate start per assertion.
3. **Actual joined play and bounded verification.** ONE fresh held production
   main earns commander owner, uses bounded batches for known straight segments,
   travels through exact supported entry, reaches P543 by actual steps, extracts
   offered7742 from real output, executes transfer, public inventory995/sword1/
   owners5, returns commander and executes fresh offered continuation, then
   Restart outside/fresh offered play and Quit/EOF. No direct speaker/owner/XY/
   roster injection, rollback or live object replacement. Include invalid count/
   page-open preservation and a reachable footprint early-stop; current nearest
   tie reporting stays ambiguous and open still refuses ties. Compare actual step
   counts and stdin command counts against one-step control for a bounded common
   segment; 137→2 is a target proxy, not a claim before execution. No mandatory
   second checkpoint reader, persistence fault campaign or full historical route.

These are dependent parts of one outcome; combine when supported. If all acceptance
is reached sooner, review achieved outcome; do not consume N for ceremonial runs.

## Observable acceptance at finite PORT_ONLY scope

1. Public optional-count grammar executes1..256 bounded actual steps; omission
   preserves single-step behavior. Prevalidation refuses all malformed counts/
   directions/arity/disabled/open-page cases with state/file preservation.
2. Real Player axis order/slide/footprint/nearest semantics match repeated singles;
   first fully blocked attempt stops, requested/completed progress is accurate,
   partial movement never claims unchanged. Same Player/scene identities retained.
   No auto interaction, travel, roster/effects, owner or checkpoint mutation by walk.
3. Ordinary held main completes the actual reward→walk/travel→P543 transfer→return/
   offered continuation→Restart/fresh/Quit route using batches. Offers come from
   observed output; public state proves paired debit/recipient and no walk grant.
   Record executed steps/protocol commands as a measured proxy. No speed claim
   without timing baseline; optimization otherwise UNMEASURED.
4. Retain binary startup/stdin/stdout/stderr and command/Quit/EOF spans, actual
   argv/cwd/PID/exit and relevant before-launch sources/config/pins. Declare ONE
   finite movement/session/file contract and compare every actual read/refusal
   and adjacency; use exact independent key/path/type/successor guards before
   indexing. Behavioral regression: wrong ignored count, step bypass, blocked
   continuation or false unchanged must fail observing checks. Small named record
   controls only where needed; inspect ALL details; no generic proof framework,
   count/hash treadmill, replacement fixtures or old-verdict promotion.

## Boundaries and review

BACKGROUND ONLY; desktop terminally paused: no Tk/game/DXWnd/focus/input/capture/
native-memory/debugger/audio or renewed attempt. Resolve roots via host_paths;
verify each mutation stays in project_root/outside protected roots. NEW runs only;
no resource swap/full game copy/external cleanup. Preserve l10/l2 save/load profiles,
existing one-step behavior, travel exact entries and current admission limits.

No l2 blocked landing/P72 search, pathfinder, saved XY/paid-owner profile, schema
expansion, AI/follow/formation, stock/commerce/equipment/combat/quest engine or
native-world parity. Prior C209/C214/C215 outcomes and raw artifacts frozen.
Do not repair C215 copied probes/cleanup as another proof task.

Review by1956/before1957, or early on achieved outcome/material route invalidation/
protected-file need/repeated equivalent failures with no useful in-plan alternative.
Immediate safety stops remain. All starts including failed/interrupted count toward
hard10. No new driver/user gate, accounting reset or renamed unresolved outcome.
No user-only prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
STOP/mode/pause/owner/roles/standing authorization unchanged; only operator clears
STOP. project_complete:false. Latest review: reviews/review-RE-C215-r4.md.

Parent verifies bridge and reviews/transitions/RE-C215-r4-to-RE-C216.receipt.json,
aligns compact factual STATE/NEXT preserving Iteration1953/history/lessons and
C215 CLOSED PARTIAL, activates NOT revises, then ONE verified acknowledged C215
reporter with fresh parent recorded_utc before1954. No C216 start in this review.
