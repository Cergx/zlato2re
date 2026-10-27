<!-- re-reports {"cycle_id":"RE-C062","revision":3,"review_baseline":1268,"N":3} -->

# Active autonomous RE iteration reports

RE-C062r1/G2,N4,baseline/review1261,zero starts/reports;first eligible1262,
review by1265 or a standing early criterion. One coherent ordinary L1_3
movement/Kotar/earned-owner/dated-Journal session,not fixture playback.
Required FIRST: justified command-time actor-side native experiment producing
actual finite movement inputs,independent mapping and positive/rejected controls.
No guessed terrain,assumed loaded world,RL_5 data transfer or natural dialogue
admission. Only supported bounded motion;explicit admission/unproven policies
remain admitted/PORT_ONLY. Final serial both-scale ordinary consumer required.

C061 CLOSED SUPERSEDED BEFORE EXECUTION finalr1/G5,zero starts/reports,
iteration_range:null,acceptance_met:false,project_complete:false. No RE or
gameplay added. Caption/name outcome useful read-only usability,not a necessary
progression dependency. Verbatim plan/criteria/reports archived BEFORE reset:
reviews/archive/RE-C061/. Genuine replaced outcome,not bootstrap or an in-cycle
revision;ONE fresh closed-C061 @task result/acknowledgement still required.

C020 stays CLOSED PARTIAL with all eight research-only starts976–983;
its justified-discriminating-native-experiment condition permits the proposed
method,NOT a renamed Client provider census or a recovered terrain claim.
C060 stays CLOSED PARTIAL,all ten starts1252–1261 PARTIAL,no pause-input
consumer acceptance;its reporting and C059 reporting remain acknowledged.
Preserve every earlier failure/accounting/acceptance limit;no prior upgrade.

Review:reviews/review-RE-C061.md.
Ready transition:reviews/transitions/RE-C061-to-RE-C062.json.
Required closed-C061 reporter input:reviews/archive/RE-C061/reporter-inputs.json.
Default verifies bridge/transition,aligns factual STATE/sole NEXT at1261,
activates C062 and independently verifies/acknowledges ONE zero-start C061
cycle_result with parent-clock recorded_utc BEFORE any1262. Do not repeat
C060/C059 reporting. This administrative review started no substantive work.
Shared STOP/mode/single-primary/accounting gates unchanged;no new driver/
role/config/user permission. UA-C023-ATTACH optional/dormant;UA-OMO-VERSION fulfilled.

<!-- re-start {"iteration": 1262, "iteration_id": "Iteration1262", "cycle_id": "RE-C062", "started_utc": "2026-10-27T00:17:13.928907+00:00"} -->

<!-- re-report {"iteration": 1262, "iteration_id": "Iteration1262", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "e3e1b69a6d24fe7f77bdb24df7527019c480eaa6ef4fd5ffca3c785cdc7d5a1f"} -->
# Iteration1262 — RE-C062 r1/G2 — PARTIAL (native discrimination achieved, no integration)

Durable begin `2026-10-27T00:17:13Z`, single start (1/4 interval, 1/10 cycle).

## Native result (one bounded disposable slot0 run, `live-run/`, COMPLETED, cleanup_ok)

- Loaded pinned slot0.sav (`6c838fdb...`) via the 3-click prefix with a corrected
  green-frame row0 highlight gate (mean-luma gate fails on this menu: 136.2 vs 137.8).
- Same-instance actor join: Server player[0] → registry actor entity 22
  (`0x10ee89f0`, vtable `0x1408e4a8`, pos `[3354,643]`, cell `[279,71]`) ==
  Client selected ID 22. Local 12×9 camera mapping does NOT apply to this L1_3
  actor (world coords ~12.5× the RL_5 scale); client points were resolved through
  the proven cursor-world convergence loop instead.
- One command-time occupancy frame captured (348×348, key `0dfc4a3d...`,
  RL_5-only bounds `[54,64,80,90]` absent — L1_3 domain unmapped, honest limit).
- Two adjacent ground commands REJECTED with destination `[0,0]` while the indoor
  Kotar trigger dialogue was open (`Верховный Жрец Котар: Не задерживайся здесь.`).
  Far command correctly rejected offscreen (negative control).
- One delivered ESC dismissed the dialogue; the actor auto-moved `[279,71]`→`[287,80]`;
  retried adjacent command ACCEPTED: destination `[280,71]`, mid-flight `[282,76]`,
  settled `[280,71]`. First proven delivered ground movement in L1_3 slot0 with a
  same-instance actor/position join and positive/rejected controls.

## Why PARTIAL

Producer attribution (which query path rejects: terrain, occupancy, dialogue gate)
is unresolved; only one delivered command; no mover integration, no Kotar use,
no owner/Journal consumer, no port change. C062 acceptance remains open.

## Method lessons (new)

- Menu highlight gates must use the selection-frame color (green-dominant
  fraction), not mean luma, when rows are near-uniform stone.
- The movement756 `(512,300)` gesture override and entity-1/vtable drift gate are
  RL_5-slot1-specific; L1_3 slot0 needs the pristine click + relaxed identity with
  the authoritative Server/Client join kept.
- Indoor trigger dialogue consumes ground clicks: dismiss (ESC) and re-sample
  before concluding terrain rejection.

Evidence: `evidence/product-iteration-1262.json`. Driver: `drive.py` (+`helpers.txt`,
`sampling.txt`, `plain_mc.txt`, `observe.py`, `live.py`). No production/test change.
<!-- /re-report -->

<!-- re-start {"iteration": 1263, "iteration_id": "Iteration1263", "cycle_id": "RE-C062", "started_utc": "2026-10-27T01:50:57.825870+00:00"} -->

<!-- re-report {"iteration": 1263, "iteration_id": "Iteration1263", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "191b65f4b401a5386041bbd8165333325da1a08fcbf235b50e7a5fd1fc3439c9"} -->
# Iteration1263 — RE-C062 r1/G2 — PARTIAL (series robustness + auto-move mapping)

Durable begin `2026-10-27T01:50:57Z`, second start (2/4 interval, 2/10 cycle).

## Native result (`live-run/`, COMPLETED, cleanup_ok, inputs intact)

Same actor entity 22 at `[279,71]`. ESC-first, then three serial adjacent commands:
- `[280,71]`: destination read `[287,80]`; traversed `[282,76]`→`[287,80]`, settled there.
- `[279,72]`: destination `[287,80]`; settled `[287,80]`.
- `[278,71]`: ACCEPTED; full traversal `[282,76]`→…→`[278,71]`, settled exactly.
- Far `[339,131]` rejected offscreen (negative control holds).

Producer mapping: the `[279,71]`→`[287,80]` vector is the engine's own auto-move on
Kotar-trigger-dialogue dismissal (identical vector in 1262 with no accepted command
between ESC and arrival). Clicks issued mid-transit do not retarget until arrival;
only the post-arrival command takes destination. 38 sample rows, 1 world frame.

## Why PARTIAL

Two of three serial commands delivered with traversal; rejection-vs-transit semantics
now mapped. Query-path producer still unresolved; no mover/Kotar/owner/Journal
integration; no port change. C062 acceptance remains open.

Evidence: `evidence/product-iteration-1263.json`. Driver cloned from 1262 with
ESC-first series sampling. No production/test change.
<!-- /re-report -->

<!-- re-start {"iteration": 1264, "iteration_id": "Iteration1264", "cycle_id": "RE-C062", "started_utc": "2026-10-27T01:55:35.900090+00:00"} -->

<!-- re-report {"iteration": 1264, "iteration_id": "Iteration1264", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "496f03c7b9fc584f8d77fcc8daaf9915b589a8e58bd8be172ee8496e98ec5c09"} -->
# Iteration1264 — RE-C062 r1/G2 — PARTIAL (bounded mover integrated + accepted)

Durable begin `2026-10-27T01:55:35Z`, third start (3/4 interval, 3/10 cycle).

## Implementation (plan step 2)

- `replay/l13_movement.py`: `L13Movement` on the 17 native-traversed cells with
  21 proven edges; direct steps only; fail-closed domain/edge guards preserving
  motion/session; shared 12×9 geometry and scenario tick constants.
- `replay/input_play.py` L1_3 branch only (RL_5 untouched): mover construction,
  domain/entity/destination overlay, ground-click routing after dialogue/HUD
  guards with viewport-crop mapping, 16ms tick. Debug Player/arrows/pan intact.
- `replay/README.md`: bounded-mover section with PORT_ONLY limits.
- `tests/test_l13_movement.py`: 7 boundary tests (arrival, long leg, refusals,
  noop, bad start, idle).

## Verification

- Unit: 7/7 new; regression: ground-movement 32/32; viewer smoke passed.
- Real-Tk fitted scales 1+2: command→arrival `(280,71)` world `(3370,643)`;
  outside-domain refusal holds session; advance ablation shows loss, exact
  restoration, retry arrival `(279,71)`; zero callback exceptions; visible quit,
  destroyed root, mainloop returned. Manifests `attempt1/scale{1,2}`: passed.
- Domain outline + arrival dot visibly render (`domain-proof.png`).
- One real bug found by acceptance and fixed: `advance()` crashed when the
  arrival reset ran inside the tick loop (`_step_velocity(None)`); guarded.

## Why PARTIAL

Motion is calculated PORT_ONLY on proven cells, not native route parity;
Kotar/owner/Journal not yet linked to walking; steps 3 (serial consumer) and 4
(refusal/recovery) remain open. C062 acceptance remains open.

No native game launched for integration. Evidence `product-iteration-1264.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1265, "iteration_id": "Iteration1265", "cycle_id": "RE-C062", "started_utc": "2026-10-27T02:06:36.013558+00:00"} -->

<!-- re-report {"iteration": 1265, "iteration_id": "Iteration1265", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "023976698819b1df6a040803898b567cd9f9b4614c1f75ac112078928ea431fb"} -->
# Iteration1265 — RE-C062 r1/G2 — PARTIAL (linked walk/Kotar session, both scales)

Durable begin `2026-10-27T02:06:36Z`, fourth start (4/4 interval, 4/10 cycle).

## Consumer result (real-Tk fitted scales 1+2, passed/passed)

One serial session per scale: walk `(279,71)`→`(280,71)` with mover arrival;
admitted Kotar entry with visible initial page (`Доброе утро, Вертас...`) and
reply rows (`Я слушаю.`); walk-back `(280,71)`→`(279,71)` with arrival while
dialogue state persists; visible quit, destroyed root, mainloop returned, zero
callback exceptions. Screenshots per phase at both scales.

## Why PARTIAL

Owner1019 earning, item inspection, Journal open/close and pan are not yet in
the serial chain; source-refusal step 4 is open. C062 acceptance remains open.

## Interval close

N=4 interval is spent (1262–1265). Mandatory independent `re-strategist`
review is now due before any 1266: request review, await the verified
revision/transition decision, apply it, then continue.

Evidence: `evidence/product-iteration-1265.json`. Harness: `acceptance.py`.
No production change; no native game.
<!-- /re-report -->

<!-- re-start {"iteration": 1266, "iteration_id": "Iteration1266", "cycle_id": "RE-C062", "started_utc": "2026-10-27T02:16:10.908896+00:00"} -->

<!-- re-report {"iteration": 1266, "iteration_id": "Iteration1266", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "2578e5a11a027ba80b693695b270d0a635710df36fa0c35691a8cee7451dd6ff"} -->
# Iteration1266 — RE-C062 r2/G2 — PARTIAL (producer repair + ordinary-path proof)

Durable begin `2026-10-27T02:16:10Z`, first r2 start (1/3 interval, 5/10 cycle).

## Repair (r2 step 1)

- Edge audit: 15 sampled directed legs, all 8-adjacent; pruned 6 unsupported
  pairings (unrouted commands, unproven reverses, sample-gap edge, long reverse).
  `SAMPLED_EDGES`/`ADMITTED_EDGES` now explicit; `PROVEN_EDGES` is their union.
- Coordinate join: world↔cell 12×9 exact; cursor→world per-command convergence;
  camera transform UNKNOWN but unused. Fixed viewer click mapping to crop-zoom
  math (the old full-scene mapping mistargeted) + missing L1_3 notice label.
- Timing: RL_5 scenario constants kept as explicit PORT_ONLY policy.

## Ordinary-path acceptance (scale 1, passed)

Captured bound `on_image_click` with live crop geometry; visible `Quit viewer`
button: ordinary command→arrival `(280,71)`/`(3370,643)`, outside-domain refusal
holding session, advance ablation loss/restoration/retry arrival, zero callback
errors, mainloop returned, root destroyed.

## Why PARTIAL

Native query-path producer still open; scale-2 ordinary run pending; serial
consumer on the repaired mover pending; steps 2–4 continue.

Tests 10/10, ground-movement 32/32, smoke passed. Evidence
`evidence/product-iteration-1266.json`. No native game.
<!-- /re-report -->

<!-- re-start {"iteration": 1267, "iteration_id": "Iteration1267", "cycle_id": "RE-C062", "started_utc": "2026-10-27T02:29:05.034437+00:00"} -->

<!-- re-report {"iteration": 1267, "iteration_id": "Iteration1267", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "aa542be1f1601de6460641ec1fb517bfbbc240896b667dae0016c1622a2ede64"} -->
# Iteration1267 — RE-C062 r2/G2 — PARTIAL (scale-2 + repaired serial consumer)

Durable begin `2026-10-27T02:29:05Z`, second r2 start (2/3 interval, 6/10 cycle).

## Results

- Scale-2 ordinary-path acceptance passed on the repaired mover (command, refusal,
  ablation/restoration/retry, visible quit, zero callback errors).
- Repaired serial consumer passed at scales 1+2 via ORDINARY paths only:
  ordinary-click walk-out with arrival, visible-button Kotar entry with initial
  page/replies, ordinary-path refusal, visible Quit with mainloop return and
  destroyed root. Walk-back retired (reverse edge pruned). Screenshots per phase.

## Why PARTIAL

Owner earning/item/Journal/pan still outside the chain; query-path producer open;
r2 step 4 (source refusal/recovery) untouched. One r2 start remains before review.

Evidence: `evidence/product-iteration-1267.json`. Harnesses: 1266 acceptance
(scale-2 manifest) + `runs/iteration1267-c062-scale2-serial/acceptance.py`.
No production change except none; no native game.
<!-- /re-report -->

<!-- re-start {"iteration": 1268, "iteration_id": "Iteration1268", "cycle_id": "RE-C062", "started_utc": "2026-10-27T02:31:58.483980+00:00"} -->

<!-- re-report {"iteration": 1268, "iteration_id": "Iteration1268", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "ace94bd07388d49e53d2c6116bf2aee8e533a1c2714d26ddfb0de41eb34a3858"} -->
# Iteration1268 — RE-C062 r2/G2 — PARTIAL (refusal/recovery joined; interval spent)

Durable begin `2026-10-27T02:31:58Z`, third r2 start (3/3 interval, 7/10 cycle).

## Consumer refusal/recovery (scale 1, passed, zero callback errors)

- Command-disconnect FIRST in the live serial consumer: only the command
  connection broken, loss observed (cell held, settled), exact restore,
  ordinary-click retry arrives `(280,71)`. Then walk, Kotar entry, refusal,
  visible Quit.
- Real required-input refusal: corrupted `slot1-rl5-movement.json` (consumed by
  `L13Movement` construction) fails the viewer closed, rc=1, readable
  `JSONDecodeError`, no window. Exact same-path restoration (sha match, no cache
  reset) + passed post-restore serial. Source file byte-identical afterwards.

## Why PARTIAL

Owner/item/Journal/pan still outside the chain; query-path producer open.
R2 interval spent (1266–1268, 3/3); mandatory review due before any 1269.

Evidence: `evidence/product-iteration-1268.json`. Harness: `acceptance.py`;
`source-preimage.json/.sha256`, `source-refusal.json`. No native game.
<!-- /re-report -->

<!-- re-start {"iteration": 1269, "iteration_id": "Iteration1269", "cycle_id": "RE-C062", "started_utc": "2026-10-27T02:40:45.528821+00:00"} -->

<!-- re-report {"iteration": 1269, "iteration_id": "Iteration1269", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "c29ef488ca21c3173003a9033c6394a645a460762600bb023112a6a5c4596f7d"} -->
# Iteration1269 — RE-C062 r3/G2 — PARTIAL (scale fix + extension probes)

Durable begin `2026-10-27T02:40:45Z`, first r3 start (1/3 interval, 8/10 cycle).

## Scale-unit fix (production)

`on_l13_ground_click` now scales crop units back to full-res world px and
rejects outside-photo clicks. Scale-2 arrival re-proven via a real in-photo
click (451,50); the old (967,149) hit was a numerical accident (missing ×2
compensated by out-of-image x). Scale-1 regression passed; refusal probe moved
to on-photo off-domain (200,100).

## Extension native run (`extension-run/`, COMPLETED, cleanup ok)

Same actor 22, rally `[279,71]` this run. `(280,71)`/`(279,72)` rejected with
rally vector `[287,80]`; `(278,71)` accepted+settled (2nd confirmation); new
`(279,70)`, `(280,72)`, `(278,70)` destination-accepted and settled-exactly
with transit unobserved — admitted entry cells, NOT edges. No new edges.

## Why PARTIAL

Second connected leg still needs a from-new-cell native run; owner/Journal
chain and query-path producer open. Two r3 starts remain.

Evidence: `evidence/product-iteration-1269.json`. No test change (mapping is
viewer behavior covered by acceptance, not unit scope).
<!-- /re-report -->

<!-- re-start {"iteration": 1270, "iteration_id": "Iteration1270", "cycle_id": "RE-C062", "started_utc": "2026-10-27T02:48:09.023375+00:00"} -->

<!-- re-report {"iteration": 1270, "iteration_id": "Iteration1270", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "f61d541c04f2564199be739a230f34a0ab6b2c2b20f63ed40042a6bd922f101b"} -->
# Iteration1270 — RE-C062 r3/G2 — PARTIAL (adaptive extension, no new gaps hidden)

Durable begin `2026-10-27T02:48:09Z`, second r3 start (2/3 interval, 9/10 cycle).

## Adaptive native run (`adaptive-run/`, COMPLETED, cleanup ok, inputs intact)

8-round current-cell probing, same actor 22. Rally auto-move confirmed again
(with delayed start). `(278,71)` accepted again. Rally-continuation transit
sampled adjacently `(291,86)`→…→`(294,89)` under live destination; commanded
returns `(294,89)`→`(293,89)`→`(292,89)` with before/after join.

## Domain extension (honest)

23 sampled cells, 22 sampled directed edges (all 8-adjacent verified), 2 admitted
pairings unchanged. Entry `(287,80)`→`(291,86)` explicitly unclaimed gap.
Mover/tests/README updated; ordinary-path scale-1 re-passed; 12/12, 32/32, smoke.

## Why PARTIAL

Connected second leg still needs the gap bridged; owner/item/Journal chain and
query-path producer open. ONE r3 start remains (1271) before the hard-max review.

Evidence: `evidence/product-iteration-1270.json`. Driver: `drive.py` + adaptive
sampling. No other production change.
<!-- /re-report -->

<!-- re-start {"iteration": 1271, "iteration_id": "Iteration1271", "cycle_id": "RE-C062", "started_utc": "2026-10-27T02:54:15.264306+00:00"} -->

<!-- re-report {"iteration": 1271, "iteration_id": "Iteration1271", "cycle_id": "RE-C062", "outcome": "partial", "body_sha256": "2a840733c8efac937c91babe8164aa21bbe2415135cc277cb0c19820c245cbe4"} -->
# Iteration1271 — RE-C062 r3/G2 — PARTIAL (full earn chain; cycle at hard max)

Durable begin `2026-10-27T02:54:15Z`, third r3 start (3/3 interval, 10/10 cycle).

## Serial consumer (real-Tk fitted scales 1+2, passed/passed, zero callback errors)

Ordinary-click walk with arrival; Kotar entry; all five visible reply buttons
in order through the farewell earn; close clearing choices; Journal open with
live-read earned dated row `11.05.1124 Дорога в Марвию` plus close; refusal;
visible Quit with mainloop return and destroyed root. Screenshots per phase.

## Why PARTIAL

Pan, post-earn second leg (graph dead-ends at 280/71; gap unbridged) and the
native query-path producer remain open. Cycle C062 consumed 10/10 unique starts;
honest closure review is now mandatory — no r4, no renamed continuation.

Evidence: `evidence/product-iteration-1271.json`. Harness: `acceptance.py`.
No production change; no native game.
<!-- /re-report -->
