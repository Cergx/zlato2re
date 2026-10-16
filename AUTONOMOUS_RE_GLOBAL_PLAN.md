# Autonomous RE global plan

Port baseline: Iteration946, unchanged by947. Latest strategic review: `reviews/review-RE-C001.md` (review baseline947).
This is outcome/dependency planning, not a second Current NEXT. Factual authority
and the single iteration-level NEXT remain in `AUTONOMOUS_RE_STATE.md`; cycle
ownership, accounting and transitions follow `docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md`.
User recommendations are the current bounded handoff in STATE and this workflow
setup, not a request for a new broad subsystem campaign.

## Final objective and end-to-end completion

Deliver a runnable behavioral reimplementation of GoldenLand 2 that plays the game
from a supported fresh start through its progression and ending, with integrated
native-comparable behavior rather than disconnected viewers, captures or parsers.
The whole-game scope remains `FULL_GAME_SCOPE.md` and LOOP; the current admitted
Kotar slice is not whole-game completion.

Completion requires all of the following, with reproducible native/port scenarios
and explicit coverage/remaining-uncertainty records:

- A documented launch reaches actual fresh playable world state from packaged
  resources; player identity, placement, input, camera and interaction are behavior,
  not manual scene/admission substitutes.
- Movement and natural interaction connect dialogue/script effects, inventory and
  equipment, travel/level transitions, combat, loot/trade and quest progression in
  one executable build through the game's ending, without manual state injection.
- Save/load restores the relevant world, actors, owners, script/quest state and
  dates so progression can continue without duplicated rewards or lost effects.
- Rendering/occlusion, UI, input and audio support those routes with documented
  native comparisons; captured pages and saved previews do not replace simulation.
- Independent comparisons and observing regressions distinguish calculated,
  captured/admitted and unsupported behavior. No PORT_ONLY shortcut is silently
  counted as recovered native behavior; any remaining deviation is disclosed and
  assessed against the end-to-end completion criteria.
- Runtime ownership, protected-input integrity and cleanup are demonstrated for
  native verification; the delivered port has a reproducible launch/check route.

## Evidence-backed baseline

STATE's active handoff is the compact authority. Products933–935 substantiate the
admitted initial Kotar reset, calculated entry and replacement of captured initial
world inputs by three packaged int declarations. Product934 retains actual GUI
initial-to-farewell evidence; product935 retains poisoned-anchor and blocked-capture
bootstrap controls. Existing execution includes supported replies, local script
writes, current-Hero money, farewell item1019, deferred quest/stage admission and a
dated road journal. These are bounded integrated behaviors, not unrestricted VM.

Product946 adds a native ordinary P382 equipment-request observation and reusable
runner, **no new port gameplay**. Its headless smoke did not reverify the unchanged
full Tk chain. Equipment request result2037/replies2038,2040 are text joins, not a
captured Type12 record. Sampled six owners/eleven raw items did not change.

Admission/buttons remain explicit. Captures still constrain limited row/name
bindings and provide independent comparisons. Player/art placement, HUD/preview
layout, manual camera/resource switches and inventory seed1/reset0 remain PORT_ONLY.
RL_5 movement is a measured scenario, not general saved-world restoration.
Natural equipment/combat/trade, full travel/save/load/world initialization and
unrestricted script execution are not currently supported. Kotar reopening is
disabled in the actual close callback.

Iteration947 added no port behavior and made no repeat-opening input. Its first
native run confirmed ordinary farewell closure but stopped on reference-hash
drift before re-entry; attempt-3 still showed farewell at +1s after terminal
input and stopped before a later sample. Thus the native route is not refuted.
RE-C001 is superseded; RE-C002 makes screenshot-localized reply targeting,
bounded settled closure/context confirmation and correct reference provenance
explicit dependencies of the same retained-state integration outcome.

## Dependency milestones and present status

| ID | Observable integrated outcome | Status at review947 / necessary dependency |
| --- | --- | --- |
| G1 | Admitted Kotar conversation can close and reopen while retaining world/owner/journal state | Initial-to-farewell subset implemented; repeat opening unproven and disabled. RE-C002 supersedes RE-C001's fixed-target route with visible-row/closure gates, then integrates the same bounded lifecycle gap, not natural actor admission. |
| G2 | Natural start/movement/actor interaction feeds supported dialogue and effects | Partial resource/movement and native interaction procedures exist; port actor admission and player/world identity remain open. Extend only a concrete route after supported contracts. |
| G3 | Owned item actions, combat and loot/trade affect current actors and owners | Grants exist; action/characteristic/transfer integration gaps remain. P382 needs a portable current-actor characteristic producer, not captured intel5; it is not a prerequisite for G1. |
| G4 | Travel and quest progression connect playable areas through to the ending | Bounded dated quest registration/completion projections exist; manual resource switches are not natural travel. Depends on route-specific world/entry/action contracts, not a whole-subsystem prerequisite for each slice. |
| G5 | Save/load resumes integrated progression and repeat interactions | Previews/resource loading do not establish restoration. Depends on the actual state exercised by G1–G4 and native-backed round-trip contracts. |
| G6 | Whole-game comparison and usable presentation close the final objective | Incomplete. Integrate rendering/input/UI/audio and compare real routes as they become playable; do not defer all integration to a final big bang. |

Milestones are dependency outcomes, not a fixed research queue or compulsory
subsystem rebuild. Each cycle chooses one executable supported subset with an
immediate consumer. Repeated no-port work must materially narrow a named blocker;
two equivalent failures or a material departure trigger review, not relabeling.

## Uncertainties and optimization restraint

G1 still requires an ordinary post-farewell native repeat control: page/replies,
retained named values and per-conversation reset/generation. First947 closure
does not establish repeat; attempt-3 immediate nonclosure does not refute it.
Use live screenshot row bounds and a recorded image/client/screen transform,
not unchanged inherited terminal coordinates. Successful-load reset from933
alone does not establish repeated-open behavior. Full pre-dialogue write history
was not recovered by935. No later P382 reward/transfer is established by946;
do not retry unchanged terrain-disconnected P618 or restart camera diagnosis.

The failed946 pre-input LastPhrase assertion and both cleaned runtime wall-clock
spans remain review evidence, not optimized-away accounting. Reuse the retained
procedures and narrow comparisons; there is no measured performance improvement
or evidence supporting a separate optimization cycle now. Record actual costs
when a demonstrated bottleneck justifies a bounded measured change.

Iteration947's three launch spans191/165/176s (~532s total) are a whole-run cost
proxy. Reference drift and a false-negative broad content crop are demonstrated
observation/setup friction; no speedup is measured. Resolve the bounded reference/
visible-row gates for their immediate G1 consumer, not a generic harness rewrite.