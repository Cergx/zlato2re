<!-- re-plan {"cycle_id":"RE-C082","revision":2,"status":"active","type":"One native-backed owned-item equip/unequip action in the existing RL_5 playable session","global_milestone":"G3","baseline_iteration":1362,"review_baseline":1367,"N":3,"latest_review":"reviews/review-RE-C082-r1.md"} -->

# RE-C082 — Use one actually owned item, not another inventory preview

## Coherent outcome and accounting

In the EXISTING RL_5 playable viewer, transfer ONE actually owned eligible
non-quest item between its carried and equipped containers through ordinary
player actions, retain it through supported movement/Zemfira dialogue/close,
and reverse the transfer without loss or duplication. Prefer a weapon; first
establish an eligible item from the configured session and native contract.
Presentation may be explicitly PORT_ONLY; item eligibility, ownership,
container identity and transfer behavior must be independently supported.
This closes a concrete G3 blocker between inspection and combat preparation,
not a complete inventory/equipment/combat subsystem.

C082r2/G3/N3, original baseline1362, review1367. Preserve ALL five unique
starts1363–1367 and their five PARTIAL reports; none unfinished. Cycle5/10,
new interval0/3; first1368, mandatory review no later than1370 (cycle8/10).
N3 budgets a dependent producer→implementation→consumer interval, not three
mandatory microtasks or a promise of acceptance. Hard cycle maximum remains10.
Review early only on achieved outcome, material route/scope invalidation,
necessary protected-file change, equivalent failures with no useful in-plan
alternative, or immediate safety stop. Local query/harness repairs stay in-plan.

C081 CLOSED COMPLETED finalr4,1355–1362=8/10,all canonical COMPLETED,
acceptance_met:true/project_complete:false; two starts intentionally unused.
All previous parked outcomes and their accounting/qualifications remain parked.
This is NOT a renamed C039 total/C040 attribute-capacity, C012/C013 P382 query,
C045 item-removal trigger, C049 merchant/trade or C062 movement acceptance.

## Necessary producers and reuse

1. Bind the configured RL_5 Hero to its SAME-session current owner and one
   actually present eligible non-quest item. Establish native carried versus
   equipped container/slot identity; do not equate a BT_HERO root list, saved
   preview, sample icon or guessed UI slot with live ownership. Existing
   `hero_record`, saved owner rows, `inventory`, `item_catalog`, SEF/person
   bindings and retained native actor samples are starting points, not
   automatic admission. Native eligibility and item availability are UNKNOWN.
2. Recover the bounded ordinary equip/unequip caller and its real input
   producers: selected record, source/destination container, eligibility and
   failure/transfer result. Use targeted existing analysis and a same-instance
   native before/action/after/reverse observation where permitted. Reuse the
   existing native/UI capture and identity gates. `herowear.scr` categories
   and item names are clues, not proof of an action or equippability.
3. Implement only that supported transition in existing Python owner/session
   models and existing RL_5 inventory surface; migrate affected callers,
   preserve raw rows, and expose ordinary Equip/Unequip actions. No second
   viewer/terminal, parallel actor/VM, hand-seeded inventory or art-as-item.
   Integrate as soon as the required bounded contract closes.
4. Exercise the actual player consumer and existing movement/dialogue together.
   Fixtures, parser output, getters and detached transfer helpers are intermediate,
   not a substitute for this outcome. These are dependent checkpoints, not a
   prescribed split across starts.

### r2 method correction: close the real action/source before more queue archaeology

1363–1367 established owner/hover candidates and a gated request path, not a
transfer. Start from the retained Hero candidate owner2/index99/kind0/ref548/
amount1 and its unique semantic hover join; rebind current process/actor/owner
before action. Retained addresses/indices are observations, not cross-run identity.
The owner3/ref702 gear control is not an admitted Hero item or substitute.
Resolve the candidate's non-quest status and actual requirement/gate result,
then use the permitted screenshot/foreground-gated ordinary native action and
same-instance before/action/after/reverse observations to discriminate direction
and container membership. Do not activate an unproven candidate or manufacture one.
In the SAME producer stage, establish how the configured RL_5 port owner obtains
that supported item. A raw runtime dump, saved preview or successful native action
does not by itself supply this missing admission/initialization path.

Use targeted static caller/consumer recovery only for the unresolved action leg;
event0x49 and queued codes7/8 are clues, not named Equip/Unequip directions.
Follow the exact request storage/consumer or discriminating native observations,
not another capped global-reference inventory or one-function-per-start sequence.
The256-reference truncation is not absence; collapsed-switch output is not input
mapping. Reuse valid retained observations, not repeated no-action captures.
As soon as the bounded source/action contract closes, implement and exercise it
in the same iteration where feasible; do not reserve starts per assertion or scale.
If a method fails, repair/pivot within this outcome; review early only under the
existing conditions. No independent fixture or terminal readout replaces gameplay.

## Observable intended-consumer acceptance

- Retain one supported native same-owner/item before → ordinary action →
  after → reverse contract: actor/item/resource identity, container membership,
  amount and eligibility/result. If existing retained evidence supplies a leg,
  verify its applicability rather than re-capturing it by rote. Never manufacture
  a weapon, infer wearability from the quest bracelet's name, splice foreign
  inventories, or silently replace a missing producer with a fixture.
- In the actual configured RL_5 player, ordinary inventory selection/action
  visibly moves that item carried↔equipped according to the recovered contract.
  Observe source/destination membership and amount independently of the label.
  Perform an ordinary supported settled walk and current-camera Zemfira
  entry/close in the SAME live session, then reverse the item action. Total
  item identity/quantity is conserved; money, unrelated items, party/policy,
  script/Journal and movement state change only as those ordinary commands
  already require. No duplicate item or hidden reset/re-admission.
- Relevant unsupported/unowned/ineligible or active-context requests refuse
  without mutation. One connection-only transfer-edge fault must preserve the
  live owner/session; restore the exact callable and retry the same ordinary
  action successfully. Do not replace the full resolver/owner or reset caches.
  Exercise an actual required-source refusal/restoration only if a new or
  changed loader boundary is introduced; do not graft on an unrelated matrix.
- Retain actual action images, command/event boundaries, before/after owner
  observations, ordinary continuation, finite consumed product/resource pins
  and attributable process/cleanup results. Use the existing fitted viewer;
  verify the controls at the exercised scale and accessibility at its other
  supported fitted scale, not two redundant full fault matrices. Independent
  checking must join raw observations to the contract, not trust runner flags.
  No mandated child count, finalizer architecture, test count or floor increment.
  Parent runs relevant checks after owner work. Unit passes alone are not play.

## Boundaries and review/continuation

One session-local action only. No damage/stat bonus/animation, equipment-derived
capacity, full character creation, arbitrary actor/item admission, merchant,
loot, travel, native save/world restoration or checkpoint-format expansion.
Document the new action's session-only persistence limit; do not imply existing
checkpoints persist unsupported equipment. Preserve existing consumers and their
explicit captured/admitted/PORT_ONLY limits; no retroactive acceptance upgrades.
If an essential producer remains unavailable, retain evidence and use the same
cycle's permitted method alternatives/review gate; do not call a preview done.
Optimization UNMEASURED; no speculative performance/cost claims.

Resolve paths via automation.host_paths, guard every output inside project_root
and outside immutable roots. Native mutation only in runtime/disposable/work;
retained outputs in runs/. Fresh mode/STOP/ownership/foreground and unattended
input gates apply. If input is prohibited, pursue useful background producers,
not repeated attendance-only starts. No user-only prerequisite/new approval gate.
UA-C023-ATTACH remains optional/dormant; UA-OMO-VERSION fulfilled. Only operator
clears STOP. Selected native driver, specialist routes and LOOP are unchanged.

Latest review: reviews/review-RE-C082-r1.md. Decision: revise_approach, same
outcome/acceptance and same cycle. Verbatim superseded r1 plan and pre-r2 reports:
reviews/archive/RE-C082/task-plan-r1.md and iteration-reports-pre-r2.md;
revision1-closure.json declares cycle_closed:false. Recovery record:
reviews/transitions/RE-C082-r1-to-r2.pre-revision.json. Ready revision receipt LAST:
reviews/transitions/RE-C082-r1-to-r2.json. NO cycle close or reporter inputs.

Default verifies actual bridge and verify-revision, keeps factual1367/lessons,
aligns ONE NEXT to C082r2/G3/N3 original baseline1362/review1367,cycle5/10,
interval0/3,first1368/by1370,then runs revise before begin1368. Preserve all five
PARTIAL starts/reports and C081 CLOSED COMPLETED/acknowledged; no activate,
REPORTS reset, closed-cycle reporter or RESULTS_RU block. Reviewer does not edit
STATE/status/RESULTS_RU/product/evidence, apply/dispatch/start RE, run tests/
builds/game or stage/commit. REPORTS changes only its protocol-required metadata;
all subsequent bytes remain verbatim. Pending gates block substantive work.
