<!-- re-plan {"cycle_id":"RE-C656","revision":2,"status":"active","type":"investigation+conditional fix: separate the L25_1 global-map firing predicate left tied by 2971 (inside-click-on-active-pixel vs click-destination depth/class), then correct the worldmap hook endpoint semantics to the bound rule edge-flagged","global_milestone":"G2","baseline_iteration":2970,"review_baseline":2971,"N":3,"latest_review":"reviews/review-RE-C656-r1.md"} -->
# RE-C656/G2 r2 - Что именно открывает глобальную карту из L25_1: щелчок изнутри маски или точка назначения щелчка

[Review C656 r1](reviews/review-RE-C656-r1.md) · [Revision closure](reviews/archive/RE-C656/revision-r1-to-r2.json) · [C656 r1 final plan](reviews/archive/RE-C656/task-plan-r1.md) · [C656 r1 preserved reports](reviews/archive/RE-C656/iteration-reports-before-revision.md) · [2971 evidence](evidence/rl5-c656-gm2971-20261222.json) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py)

**RE-C656 r1 executed one counted start (2971, recorded completed;
five interval starts and nine ceiling starts were NOT surrendered —
the r1 review revised the approach in-cycle instead of closing): the
census reproduced the GM geometry exactly (asset0, origin (821,1197),
bbox [827,1218,1412,1440], 104557 active pixels, `GlobalMapExit`
target-less, void BFS trapped at the arrival, native 866 mask cells),
the single slot6 session pid14876 passed this cycle's own reader
gate+hit exact (3714,2470)/(309,274), reproduced the T23 arrival
(39,41), and opened global-map mode in place (parchment frame,
key3 persists, hero pos unchanged) — refuting direct-LoadArea and
cursor-from-outside-stand. But sampler3 dwells refute pure on-foot
entry onto an active pixel: stationary 8.8s on HIT (1086,1219) and
62.2s on HIT (1199,1227), 108.2s on transparent (1206,1219), all with
no mode; the map fired only on a click to (1300,1300) issued from an
active-pixel stand, hero pos unchanged. The landed port hook goals
exactly (1086,1219) and publishes map mode on arrival there — a pixel
native dwelt on without firing — so its endpoint semantics overclaim
until the predicate is separated. The r1 review therefore corrected
the COMPLETED claim to plan boundary (d) (missing observable: the
second discriminator) and, because route/session/consumer site are
proven and the question serves the same outcome, revised in-cycle
rather than closing PARTIAL. Carried parked boundaries unchanged:
POISON_DMG factor branch PARKED per C648; sheet-effect mechanism gate
parked after C646; 0x20 status-record branch PARKED per C630;
Training cross-record stage unobservable per C629; tick tail parked
after C631; capacity branch PARKED per C627; product-level
clock-gated template rows PARKED per C633; dark_boiling_blood
reopening only on an independently verified learned source per C650.
G2 remains PARTIAL; G4 remains PARTIAL.**

## Outcome

Separate, by traced hero position with sampling continuous through
each priced click, whether `RS_GlobalMap()` from L25_1 fires on
(A2) a click whose destination is an active mask pixel while the
hero already stands on an active mask pixel, or (A1) a click whose
destination is in the deep/specific interior class exemplified by
(1300,1300) — then make the port's world-map hook (`worldmap-go`
l25_1 edge landed in 2971, endpoint currently (1086,1219)) publish
map mode exactly under the bound rule, with the slot6 -> T23 -> GM
consumer route green; or, if neither discriminator fires
reproducibly, park the L25_1 GM entry (boundary (d)): withdraw the
l25_1 hook allowance to the l10_1-only state, exit-select unchanged.
One coherent outcome: no prep-only starts (each start bundles the
offline pixel-class census refresh, own gate+hit and T23 controls,
the discriminator clicks, and consumer acceptance, or the bound
park); at most two native sessions in r2 (one discriminator session
plus one delivery-failure retry with a materially changed delivery
method, never a third without new method evidence); the sampler is
owned by the driving process this time (started/stopped in-driver,
continuity asserted from row timestamps — continuity must never
again rest on an orphaned sampler from a crashed driver); no radius
expansion, no imported occupancy samples.

Retained facts the r2 census must reproduce before load: the GM
domain above; 2971's traced stands and their mask statuses via the
actual consumer (`travel.native_trigger_point`: (1086,1219) HIT
idx158, (1206,1219) transparent, (1199,1227) HIT idx158,
(1300,1300) HIT idx131, stand (1085,1199) transparent); the mask
pixel-index/depth geography from the packaged resource (indices are
a shade gradient over 104557 active pixels — name exact shallow
idx158-class and deep (1300,1300)-class points, screen-derivable
live, with the depth/class criterion stated numerically before
load); reprising route slot6 cell (309,274) -> T23 arrival (39,41)
re-derived from retained 2971 artifacts. Selection inside an opened
map mode: attempted ONLY if the census refresh names a concrete
selection observable and live-derivable point before load (2971
named none); an unobserved selection stays a carried limit on
transfer destination, not on the firing-predicate binding priced
here.

- **Discriminator leg (bundled in the first start, only if the
  census refresh gates pass).** Standard owned-launcher route under
  standing authorization (verified-window gates; no global unlock
  keys, no security-policy change, no elevation); disposable work
  runtime only, slot6 staged only there and under `runs/<id>/`.
  Gates in order: reader in situ at the slot6 load (pos/grid exact,
  retained hit-test == hero pointer) — fail = boundary (b), no
  drive. T23 leg to the (39,41) arrival control — fail = boundary
  (b). Then walk the hero to a census-named shallow HIT stand inside
  the mask (the 2971 port endpoint (1086,1219) or its census-named
  equivalent): dwell >=10s stationary is the no-fire control
  (fire here resurrects pure feet-entry — record it and branch to
  the consumer rule as bound, endpoint semantics then stand).
  **Step I:** from that HIT stand, ONE click to a census-named
  shallow HIT destination of the same class (e.g. verified idx158
  (1150,1219)), screen point re-derived live; watch with the
  sampler running. Fire with traced hero pos unchanged = A2 bound
  (inside-click-on-active). Hero walks to the destination and
  stands >=10s with no fire = A2 refuted, Step II. **Step II**
  (only if Step I no-fire): from the inside HIT stand, ONE click to
  a census-named deep-class destination ((1300,1300) class);
  fire at unchanged pos = A1 bound (destination depth/class);
  no fire = boundary (d), park (below). Frames at gate/arrival/
  stand/Step I/Step II/result. WM_CLOSE; verified reset with the
  captured-stdout artifact retained (any discarded capture
  disclosed, as in 2971 — never asserted alone).
- **Consumer acceptance leg (same bundled start as the binding).**
  On A2: the hook's publish-on-HIT-arrival is retained only as the
  command-level abstraction of walk-in + inside-click — the code
  comment and the GM test are corrected to say so (endpoint stand
  on active pixel, dwell semantics), RED first if the corrected
  assertion fails pre-fix. On A1: `walk_globalmap_plan` anchors for
  l25_1 are restricted to the bound destination class (endpoint in
  that class, not the shallow (1086,1219)), RED before the fix
  (current endpoint/new-class assertion retained), GREEN after;
  l10_1/asset3 behavior unchanged. On boundary (d): the l25_1
  allowance is withdrawn (l10_1-only hook restored) with RED→GREEN
  on the withdrawal test. exit-select unchanged in every branch.
  Controls intact: `test_exit_goal`, `test_exit_point`,
  `test_c475_worldmap`, ground-movement and journey-walk controls
  named in census. Re-pinning a radius to fit does not count.
- **Decision rule (fixed before the first r2 start).** COMPLETED
  iff this cycle's own reader gate+hit passes, the T23 arrival
  reproduces, Step I or Step II separates A2/A1 by pos-unchanged
  fire vs walk-and-dwell-no-fire (or the dwell control itself
  fires, resurrecting feet-entry as bound), AND the implicated
  port consumer is reproduced under the bound rule with controls
  intact. PARTIAL otherwise, with exactly one named boundary:
  (b) reader gate or T23 arrival fails after positive controls —
  missing observable = hero grid/hit at slot6 or the (39,41)
  arrival; (c) delivery failure on both sessions (one retry
  spent) — missing observable = the discriminator click trace;
  (d) Step II also no-fire, or A2/A1 stay tied — missing
  observable = a further discriminator (named in evidence); the
  L25_1 GM entry is then re-parked and the hook allowance
  withdrawn as above.
- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status; executing session
  must equal `session_id` in `runs/opencode-control/owner.json`.
  On mismatch: no begin, no launch, no start consumed. Runtime
  scope derives afresh from AGENTS.md and live STATE; no inherited
  launch cap, offline limit, or never-foreground precondition is
  carried.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2972 (bundled): offline pixel-class census refresh naming
   discriminator points, reader gate+hit and T23 control,
   HIT-stand dwell control, Step I (and Step II only on Step I
   no-fire), join and staged consumer acceptance under the bound
   rule (or bound park); WM_CLOSE, verified reset (retained
   captured artifact).
3. Contingency within N=3 only for the named branches: (i) the
   single delivery-failure retry session on a materially changed
   delivery method (recorded — e.g. in-driver sampler lifecycle
   plus per-click camera re-derivation — never a blind replay);
   (ii) a split consumer-acceptance pass if the binding session
   cannot land the correction. No third native session on this
   edge, no radius expansion.
4. Review due after 2974 (N=3 exhausted) or earlier on acceptance,
   on a bound park, or on material invalidation. Unused starts are
   surrendered at that review's decision. N=3 is shortened from
   the workflow default 6 for this bounded risk: the route and
   session method are retained-proven by 2971 and the discriminator
   is two priced clicks in one session (expected consumption 1;
   retry and acceptance contingencies above are the bounded reason
   it is not 1).

## Boundaries

- L25_1 GM entry only: exit-select unchanged (non-change control);
  the l10_1 world-map hook keeps its current behavior and endpoint
  rule; no active-anchor connection beyond the bound rule, no
  widened activation radius, no runtime mask adoption, no imported
  samples. The 2971 landed l25_1 allowance is provisional until
  this revision binds it: on boundary (d) it is withdrawn, on A1
  its endpoint is re-goaled — never silently retained.
- The L1_2_10 detour (C653 boundary (a)) and the reverse L1_2 edge
  are not reopened here; destination selection inside map mode is
  attempted only under the census-named observable above. Evidence
  labels stay honest: retained 2971 geometry transfers only through
  this cycle's own gates, and the 2971 dwells are cited as the
  refutation they are, not averaged away.
