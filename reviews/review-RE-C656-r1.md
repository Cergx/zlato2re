# RE-C656 r1 review — revise_approach (cycle stays open as r2)

Verdict: **2971 as executed and recorded stands (census, gate+hit, T23
arrival, map-mode opening, session/reset honesty), but its COMPLETED
acceptance claim is corrected: the r1 decision rule is NOT met.** The
discriminating predicate is tied between two player-visible rivals, and
the landed port rule already assumes the refuted one. RE-C656 does not
close; it stays open as r2 with the discriminator and the bound-rule
consumer correction in one outcome. No reporter, no activation.

## Independently checked

- Census/preregistration (`runs/re-2971/census.json`,
  `preregistration.json`, re-read): GM domain asset0, origin (821,1197),
  bbox [827,1218,1412,1440], 104557 active; `GlobalMapExit` target-less;
  void BFS reachable==1 at arrival (474,373), nearest active 955.9px;
  native BFS 7741 reachable, 866 mask cells, feet goal (1206,1219).
  Destination candidates: none named (script calls `RS_GlobalMap()`
  with no argument) — mode-entry signature frozen pre-load. Sound.
- Gate+hit (`analysis.json`, `hit1.jsonl`): pos (3714,2470), grid
  (309,274), hit == hero pointer 285486296. Exact.
- T23 control: arrival (39,41) key3 reproduced same session (t23arr).
- Map opening: `deep3frame.png` is the parchment global map with the
  red marker and date; `mapsnap` during mode: key3 persists, hero
  (1199,1227)/(99,136) unchanged. Rival (b) direct LoadArea refuted.
  Hover at stand (1085,1199) ~24s and the representative click from
  that outside stand (hero walked to (1086,1219), no fire) refute
  rival (c) cursor-from-outside-stand as priced.

## The correction (sampler3 dwells, `pos3.jsonl` run-compressed)

| traced stand | mask status (consumer-verified) | dwell | mode? |
|---|---|---|---|
| (1086,1219) cell (90,135) | HIT idx158 | 8.8 s | no |
| (1206,1219) cell (100,135) | transparent | 108.2 s | no |
| (1199,1227) cell (99,136) | HIT idx158 | 62.2 s | no |
| click dest (1300,1300) from HIT stand | HIT idx131 | fired, hero pos unchanged | **yes** |

Pure on-foot entry onto an active pixel (rival (a) as pre-registered)
is therefore refuted at two HIT dwells, not merely "internal predicate
unseparated" as in C654/C655, where feet entry fired mid-walk. What
remains tied: **A2** — a click on an active mask pixel fires when the
hero already stands on an active pixel (all earlier clicks were issued
from outside/transparent stands); **A1** — the firing click's
destination class (deep interior (1300,1300), idx131) rather than the
shallow idx158 destinations of the earlier clicks mattered. Mask
pixel indices are a shade gradient (104557 active px, many indices),
so A1 is priced as destination depth/class, not a magic index.

Consumer consequence: the landed fix goals exactly (1086,1219)
(reviewer-recomputed `walk_globalmap_plan` endpoint) and
`walk_globalmap_go` publishes `world_map_mode` on HIT arrival there —
the very pixel where native dwelt 8.8s with no fire. The new test pins
that endpoint cell. That overclaims until A2/A1 is separated; under A2
the command abstraction (walk in + implied inside click) can stand,
under A1 the endpoint must move to the firing destination class.

## Session/harness honesty

One native session pid14876 (plan cap respected): drive4 crashed at a
pointer margin; same-session drive4b continuation recovered it, but
T23-leg continuity rested on the orphaned sampler1 (3138 rows) —
luck, not method. Sampler3 (933 rows) is continuous through the GM
dwells above. The invalid first launch (`--interactive-seconds 2400`)
was refused pre-game; disclosed in evidence, though launch.log was
overwritten (only the pid14876 reset/ready lines retained). First
reset capture raced process exit, was discarded and disclosed; clean
recapture retained after the PID was gone. None of this blocks r2;
r2 owns sampler lifecycle inside its driver.

## Decision: revise_approach (plan boundary (d) missing observable)

Missing observable = the second discriminator above. Because the
route, session method and consumer site are all proven and the
question serves the same outcome, the workflow scope rule prefers an
in-cycle revision over closing PARTIAL and re-buying the outcome as a
successor. r2 (N=3, review baseline 2971, first start 2972) runs, in
one bundled start: offline pixel-class census naming exact
discriminator points; own gate+hit and T23 controls; HIT-stand dwell
control (expect no fire); **Step I** — one shallow idx158 HIT click
from inside the stand (fire at unchanged pos ⇒ A2; walk-there +
10s stationary no-fire ⇒ A1 branch); **Step II** (only if I no-fire) —
the (1300,1300)-class click from inside (reproduction fire ⇒ A1,
port endpoint re-goaled to that class RED→GREEN; no fire ⇒ boundary
(d) park, l25_1 hook allowance withdrawn). Selection inside map mode
stays a carried limit (no census observable), as in r1. Unused r2
starts are surrendered at the r2 review; no new user gate.
