# Autonomous RE global plan

Port baseline: Iteration946, unchanged by947–949. Latest strategic review: `reviews/review-RE-C002.md` (review baseline949).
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

Iterations947–949 added no port behavior. Iteration948 confirmed ordinary visible
farewell closure after corrected row targeting and a bounded Hero current-owner
bracelet-record delta, not traced grant causality, equipment or save persistence.
Its candidate-repeat named/context/input bracket was not persisted. Iteration949
repaired persistence and established actor-name/position, visible Kotar status,
cursor-ID12 and module gates, but one ordinary interaction produced no dialogue
at +1s/+5s and named/context/owner state stayed unchanged. The exact cited iter559
run also records no dialogue/Type12 result after an equivalent cursor-ID12 gesture.
This stops the candidate-click method, not every interaction path or the resource
repeat branch. RE-C002 is superseded with partial native progress and G1 unmet.
RE-C003 targets the actual consumed actor command/source and first unclosed action
disposition, reusing existing admission controls before any further native input.

## Dependency milestones and present status

| ID | Observable integrated outcome | Status at review949 / necessary dependency |
| --- | --- | --- |
| G1 | Admitted Kotar conversation can close and reopen while retaining world/owner/journal state | Initial-to-farewell subset implemented; repeat unproven and disabled. Native closure observed, but no repeat producer/effect. RE-C002 superseded; integrate retained repeat only after an independent ordinary repeat contract. |
| G2 | Natural start/movement/actor interaction feeds supported dialogue and effects | Partial resource/movement and native interaction procedures exist; port actor admission and player/world identity remain open. RE-C003 isolates the bounded Kotar action-admission gap using existing producer/source and successful P382 controls; it does not require full natural-world reconstruction. |
| G3 | Owned item actions, combat and loot/trade affect current actors and owners | Grants exist; action/characteristic/transfer integration gaps remain. P382 needs a portable current-actor characteristic producer, not captured intel5; it is not a prerequisite for G1. |
| G4 | Travel and quest progression connect playable areas through to the ending | Bounded dated quest registration/completion projections exist; manual resource switches are not natural travel. Depends on route-specific world/entry/action contracts, not a whole-subsystem prerequisite for each slice. |
| G5 | Save/load resumes integrated progression and repeat interactions | Previews/resource loading do not establish restoration. Depends on the actual state exercised by G1–G4 and native-backed round-trip contracts. |
| G6 | Whole-game comparison and usable presentation close the final objective | Incomplete. Integrate rendering/input/UI/audio and compare real routes as they become playable; do not defer all integration to a final big bang. |

Milestones are dependency outcomes, not a fixed research queue or compulsory
subsystem rebuild. Each cycle chooses one executable supported subset with an
immediate consumer. Repeated no-port work must materially narrow a named blocker;
two equivalent failures or a material departure trigger review, not relabeling.

## Uncertainties and optimization restraint

G1 still needs ordinary post-farewell repeat output and retained named/context/
owner brackets. A same-sample actor roster join, status name and cursor12 do not
establish the hit/source/descriptor consumed during a gesture or completed action.
Successful-load reset from933 is reusable, not repeat proof. First isolate the
earliest unobserved boundary using941 producer/host/Server controls,942's observed
ground-versus-actor emission distinction and945's successful ordinary P382
approach/dialogue. These are method controls, not Kotar results. A native diagnostic
must discriminate a named command/action hypothesis, not repeat the stopped
candidate click plus longer passive wait. At the first sufficient repeat contract,
integrate through existing retained state without captured-output production,
fresh world reseeding or duplicated one-time effects.

The exact historical no-dialogue citation is product949's ledger key
`RUNTIME__KOTAR_TALK_CURSOR_CLICK_15S_SETTLE_20261009`; its run/artifacts name
iter559 while its iteration field says551. Keep that provenance discrepancy
explicit. Full pre-dialogue write history and repeat semantics remain open.
P382's portable current-actor characteristic producer is a separate bounded gap;
no later reward/transfer is established by946. Do not retry unchanged
terrain-disconnected P618 or restart camera diagnosis.

Reference drift/false broad-crop rejection in947, dropped result persistence in948
and pre-input adapter KeyError in949 are demonstrated setup/observation friction.
Reuse the narrow working contracts and persist checkpoints before later gates;
do not create generic harness infrastructure. Successful948/949 run durations
198.03s/198.75s sum to396.78s as a whole-run cost proxy, excluding failed setup
and offline effort. The older947 proxy is about532s across three launches.
No comparative speedup is measured; neither an optimization claim nor a separate
optimization cycle is justified. Record actual costs if a later bounded change
targets a demonstrated bottleneck.