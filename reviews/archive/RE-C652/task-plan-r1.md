<!-- re-plan {"cycle_id":"RE-C652","revision":1,"status":"active","type":"product integration: bind wounded rest healing (idle control vs native 1h rest) on one native actor in a restable zone, pre-registered rivals from the bound sheet, staged acceptance through the kotar_terminal rest consumer, or a named bound park","global_milestone":"G2","baseline_iteration":2966,"review_baseline":2966,"N":6,"latest_review":"reviews/review-RE-C651.md"} -->
# RE-C652/G2 r1 - Отдых раненого героя: idle-контроль против нативного отдыха, предсказания записаны до загрузки

[Review C651](reviews/review-RE-C651.md) · [C651 closure](reviews/archive/RE-C651/closure.json) · [C651 r1 final plan](reviews/archive/RE-C651/task-plan-r1.md) · [C651 reports](reviews/archive/RE-C651/iteration-reports.md) · [2966 fireguard bind](evidence/rl5-c651-fireguard-20261222.json) · [Life regen](replay/life_regen.py) · [Kotar terminal](replay/kotar_terminal.py) · [Rest clock](replay/rest_advance.py) · [Dec-12 experimental rest](runs/experimental-rest/result.json) · [Life regen evidence](evidence/life-regen-20261212.json)

**RE-C651 closed COMPLETED at revision 1 (one counted start 2966; five interval
starts and nine ceiling starts surrendered at the early acceptance review): a
different learned entry (slot1 Огненный щит 67, shad_fireguard) completed through
its real combat consumer — census frozen pre-load (14/25 executable before native
skill gates; retained families empty with capture71 mirror positive control), the
first selection Щит ветров 65 native-screened out on its red shadow-skill-4
tooltip before any arming, the switch to 67 covered by the plan's named
contingency with its EP5/AP10 + [5,28,1104,2560] prediction already frozen, one
tooltip/hit-pointer-verified cast on Земфира debiting adjacent EP/AP
50/23 -> 45/13 with LIFE unchanged and the exact delayed record appended by
6.110 s; staged known_spells/projection/step_attack acceptance passed with no
product change (227 tests OK). Limits carried: the separate 15 AP arm debit is
unassigned (not the cast price), downstream FIRE_RES mitigation and live tick
expiry are unobserved, 65 is refuted for slot1's skill only. RE-C652 compares
distinct deliverables (C651 review) and rejects another spell through the same
consumer, downstream mitigation without a native fire source, live-tick
continuation of the same outcome, and the global-map transfer with unobserved
map selection; it takes the distinct player action of resting while wounded.
Carried parked boundaries unchanged: POISON_DMG factor branch PARKED per C648
(no return in any outcome); sheet-effect mechanism gate parked per C646; 0x20
status-record branch PARKED per C630; Training cross-record stage unobservable
per C629 (consumer tick assertion landed in C631); tick tail parked after C631;
trigger_11 PARKED per C628; capacity branch PARKED per C627, not mixed in;
product-level clock-gated template rows PARKED per C633; dark_boiling_blood
reopening only on an independently verified learned source per C650. G2 remains
PARTIAL; G4 remains PARTIAL (connected progression and ending open).

## Outcome

Make wounded rest healing bound end-to-end: exactly one wounded native
actor/state in a restable zone, with idle-control healing over a measured
game-time span **and** native-rest healing over one nominal hour adjacent-joined
(LIFE/clock/rate reads), port predictions pre-registered from the bound sheet
before any load, and the staged pin landed through the arm's actual consumer —
the kotar_terminal `rest <hours>` command state (`LifeRegen`) — or prove the
named boundary and park. One coherent outcome; census bundled in the first start
before any native load; no prep-only starts (each start bundles
census/pre-registration, the measurement or retained join, and consumer
acceptance, or the bound park); no invented values (expected heal counts must
be computed from the bound sheet by the existing formula before loading); the
wounded starting LIFE may be installed only through the proven Dec-12
save_editor experimental route on the disposable work copy, labelled as an
input state with hashes — never presented as a found save state, and baseline
saves are never touched.

- **Candidate state criteria (fixed before the first start).** One hero actor
  whose bound sheet has native skill 20 (sheet dword 31) > 0, so the proven
  regeneration gate is open, and whose LIFE sits below max by more than the
  largest predicted heal in the measurement (cap must not mask the count), in
  an area proven restable by retained evidence. Primary route: the Dec-12
  experimental-rest route (slot10-installed wounded copy loaded into L1_2_10,
  runner runs/20261212T085909.414365Z-input-f1e4df86) if its joins name the
  exact install/load/rest inputs. Named pivot: the slot4 guardhouse route of
  runs/regen-watch/exp*.json (same consumer, no new cycle). Excluded as the
  measured hero: sheet-parameter variants (crafted con/skill20 edits are Dec-12
  controls, not the hero), skill20=0 states (gate closed; retained control
  only), and any state whose wounded install cannot be hash-verified in the
  work copy before load.
- **Census leg (first start, before any load).** Join: the Dec-12 experimental
  result + runner manifest (segments classified: load-transition contamination
  with 162 rejected samples, idle 59.9893 real s / 3599.94 game s LIFE 4->16,
  rest 0.9986–1.0052 real s / 3596–3715 game s LIFE 6->16, rates 1->60->1); the
  guardhouse points (edi 306 -> ~360 spacing / 10 per rest hour; 228 -> ~240;
  168 -> 240 / 15 per hour; 114 -> ~120; skill20=0 never); evidence/
  life-regen-20261212.json; and both consumers (`LifeRegen.advance_rest_hours`
  behind kotar_terminal `rest`, whose print is labelled PORT_ONLY today, and
  the clock-only `advance_rest` projection in scenario_demo). Positive control
  required before any emptiness claim: the guardhouse edi-306 rest point
  (10/hour) must be re-found in the retained joins. Record what Dec-12 does not
  discriminate: sequential idle-then-rest segments on one actor with a
  contaminated load transition and no per-tick LIFE trace.
- **Pre-registration (before any fresh load).** From the measured hero's bound
  sheet (constitution dword 1, skill20 dword 31, LIFE/max via the bound
  FUN_1400c304 formula): edi = `regen_interval_seconds(con, skill20)`, and the
  predicted LIFE after exactly 3600 game-seconds idle and after one nominal
  rest hour under each rival: (R1) preserved-credit — heals = elapsed//edi
  with remainder carried across segments (edi 306: 11/hour idle and rest);
  (R2) rest-quantized — during accelerated rest the clock advances in ~120
  game-second ticks and each heal resets the pending elapsed, spacing
  ceil(edi/120)*120 (edi 306: 10/rest hour; this is the port's current rest
  model — state the exact code reading in the evidence, including what
  `advance_rest_seconds` does with remainders outside rest); (R3)
  rest-is-clock-only (no heal while resting; falsified if the Dec-12 rest
  segment joins cleanly, kept until then); (R4) the x0.85/x0.55 mode branches
  behind the unidentified global flag (invoke only if a measured ratio matches
  their spacing; then the missing observable is the flag/mode source, named).
  A count is discriminating only if R1 and R2 predictions differ for the chosen
  sheet (edi not a multiple of 120 within the span); if they coincide, that is
  recorded and the second-duration branch (3h) is the named discriminator.
- **Native measurement leg (same or later start, only if the census leaves a
  rival undiscriminated — expected).** Standard owned launcher route under
  standing authorization (verified-window and positive-control gates; no global
  unlock keys, no security-policy change, no elevation). Install the wounded
  copy only via the proven save_editor experimental route on the disposable
  work slot (hash recorded, labelled input state); load; verify actor sheet
  dwords, LIFE, area and clock rate adjacent before any segment. Idle control:
  rate-1 observation over >=3600 game seconds with periodic LIFE/clock reads
  and no input but focus gates. Rest segment: native rest UI 1h with the rate
  bracket (1->60->1) bracketed by reads, adjacent pre/post LIFE+clock. A
  per-tick LIFE trace segment is authorized **only** if the counts contradict
  both R1 and R2 (that contradiction is the named trigger). WM_CLOSE; verified
  reset; baseline hashes match. Two segments on one actor are one measurement
  of two modes, not two independent samples — stated in the evidence.
- **Consumer acceptance leg (same bundled start as the binding).** Join
  stage-by-stage (sheet gate -> edi -> idle count -> rest count -> nominal
  clock -> cap behaviour) against the native observables, then land the staged
  acceptance through the kotar_terminal rest consumer: terminal state built
  from the bound sheet/LIFE, `rest 1` healing exactly the bound count (or the
  implicated site in `replay/life_regen.py` fixed on a bound divergence),
  clock `finish_rest` semantics unchanged, and the healed LIFE surviving the
  existing save/load checkpoint path only if that path already carries it
  (otherwise name the boundary; do not invent persistence). RED before any
  consumer fix through the intended consumer; GREEN after, with the life-regen
  tests, kotar-terminal tests and test_scenario_demo green and non-change
  controls intact: guardhouse interval points, skill20=0 never-heals, rest
  hour choices {1,3,6,12,24}, C651 fireguard pin, C650 spellbook lists. If the
  port already reproduces the bound counts, the staged pin itself is the
  acceptance (C631 shape) and the PORT_ONLY label on the regen print is
  revisited only insofar as the bound rest segment supports it.
- **Decision rule (fixed before the first start).** COMPLETED iff idle+rest
  heal counts are bound on one wounded native actor/state (fresh measurement,
  or a retained join the census proves already discriminates R1/R2 with the
  guardhouse positive control) **and** the staged kotar_terminal rest pin
  passes against the bound counts with controls intact (a refuted
  pre-registered rival corrected to the bound observables still completes;
  re-pinning the model to a fit does not). PARTIAL otherwise, with exactly one
  named boundary: (a) the counts cannot separate R1/R2/R4 because per-tick
  heal spacing was not observed (missing observable = timestamped LIFE
  increments during rest, after the one authorized trace branch); (b) delivery
  failure on the proven route and the slot4 pivot (missing observable = a
  native wounded actor in a restable zone); (c) the installed wounded state is
  unloadable or its sheet/LIFE cannot be verified adjacent on the standard
  route (missing observable = a loadable wounded actor with bound sheet).
- **Pre-begin gate (consumes no start).** Before `begin`, re-read STATE mode,
  STOP, owner and workflow status; executing session must equal `session_id`
  in `runs/opencode-control/owner.json`. On mismatch: no begin, no launch, no
  start consumed. Runtime scope derives afresh from AGENTS.md and live STATE;
  no inherited launch cap, offline limit, or never-foreground precondition is
  carried.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2967 (bundled): census over the Dec-12/guardhouse joins with positive
   control; choose the primary route; pre-register R1–R4 counts from the bound
   sheet; if the retained joins already discriminate, join stage-by-stage and
   land the staged consumer acceptance in the same start; else run the clean
   measurement leg (installed wounded state labelled, idle control + 1h rest,
   adjacent reads), join, and land acceptance; WM_CLOSE, verified reset.
3. Contingency starts within N=6 only for the named branches: a second rest
   duration (3h) when the 1h count cannot separate R1/R2 for the chosen edi,
   the slot4 guardhouse pivot route, or the per-tick trace segment only on an
   R1/R2 contradiction. Each contingency is a different sample or method for
   the same consumer.
4. Review due after 2972 (N=6 exhausted) or earlier on acceptance, on a bound
   park, or on material invalidation (delivery failure on both routes without
   a remaining named branch). Unused ceiling starts are surrendered at the
   close. N=6 is the workflow default for a new ordinary interval; the census +
   measurement + contingency branches above are the bounded reason it is not
   shortened (expected consumption 1–2 starts).

## Boundaries

- No spell/combat work mixed in (C651 items are non-change controls only). No
  sheet-parameter variant as the measured hero. No invented flag/mode for the
  R4 branches. The installed wounded LIFE is a labelled input setter on the
  disposable work copy only; baseline and authoritative saves are untouched
  and reset is verified. Rest-clock nominal semantics (`advance_rest`,
  `finish_rest`) change only at an implicated site on a bound divergence.
- Evidence labels stay honest: installed-state heal counts are PROVEN_RUNTIME
  for the sampled actor/mode only; Dec-12 segment joins are retained-sample
  evidence with their contamination recorded; port derivations (exact 120 s
  rest quanta, preserved idle credit) are labelled as model until the bound
  segment discriminates them.
