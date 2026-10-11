# Portable replay and validation

This directory must not depend on x86 ABI, Windows headers, Client.dll, or live pointers.

Inputs are immutable JSONL traces described by `TRACE_SCHEMA.md`. The first tool should validate schema, normalize object identity, print phase-7 order, and flag changes in `(resource_id, ordinal, kind, key, entry)` between runs.

Keep renderer work separate. A replay renderer is allowed only after the recorder has produced a stable trace and the object/compositor contract is documented as `PROVEN` or `SUPPORTED`.

## First runnable port slice

From the repository root:

```text
python -m replay.input_play --play
python -m replay.input_play --smoke --output runs/<run-id>/playable-smoke
```

The viewer resolves immutable archives through `automation.host_paths` and
opens `l1_3` at scale 7 by default (`--scale` adjusts for smaller displays).
It renders resource-backed actors with the port player sprite. “Replay initial
captured Kotar checkpoint” shows the initial type-12 page. The “Select captured
reply: Я слушаю.” control advances only along the observed `0x3551` edge to
phrase `0x31A7`; selecting the recorded `0x31AD` reply advances to the
`0x31B3` phrase. Its verified `0x31B4` reply (“И я - один из этих трех да?”)
now advances to phrase `0x52`; only that selected reply is exposed on stage 2.
The successful lifetime-preflight capture, paired raw records, screenshot hashes,
and resource-text identity are preserved in
`evidence/scenarios/kotar-stage2-selection.json`. Earlier failed visibility
attempts remain in `startup-kotar.json` as historical branch evidence and do not
authorize this edge. The final page omits `0x31B7` / `0x3AAD` replies.
The viewer remains `RECORD_BACKED / LIMITED`: advancing pages is checkpoint
playback, not native dialogue-VM execution or quest/world-state mutation.
The captured name “Вертас” is a fixture substitution, not player-identity proof.
Altered selected keys, destination keys, unverified edges, or inconsistent
stage-2 records/timing are rejected. `D` replays the initial page;
“Quit viewer” (or `Q`) exits.

Captured incoming pages now pass through `interaction.DialoguePresentation`.
Within this one presentation scope, an unchanged record ID updates the cache
mirror without replacing or clearing content. A changed ID updates both caches
before the full-dword `phrase == 0 AND reply_count == 0` test. That clear path
removes the dialogue before any phrase/SDB lookup.

“Feed captured incoming CLEAR (lifecycle only; not a reply)” supplies the
separate recorded post-`0x3583` terminal record from
`evidence/scenarios/kotar-dialogue-clear.json`. It is not a stage-three reply,
does not fill missing reply transitions, and does not simulate a player selection.
The world, static HUD and controls remain visible after clearing.

Native cache initialization/reset and cross-object scope are UNKNOWN; the
viewer's empty `None` seed is explicitly PORT_ONLY. Nonzero phrase / zero
replies takes the content path; zero phrase / nonzero replies is known not to
clear but its content semantics remain unsupported. The portable state marks
that case unsupported and retains its last supported display, not native parity.
Native audio/linked-object cleanup, Server VM execution, and player/quest/save
state effects are not implemented by this presentation model.

### Native-supported RL_5 movement with terrain-backed direct routes

```text
python -m replay.input_play --play rl_5 --output runs/<run-id>/movement
```

This mode initializes the measured slot1/RL_5 scenario, not a general save
loader. Native Server player record 0 identifies registered entity **1**;
the Client selected-entity ID independently joins that same reference.
`ground_movement.GroundMovement` owns its floating world position and destination.
It does not use the debug `Player.step()` path or move an image in screen space.

Normal RL_5 movement now accepts terrain-clear target cells within the captured
26×26 native tile patch, with a one-cell safety border excluded from endpoints.
The viewer outlines those cells, but an outlined target is not a promise that a
route exists: every command is checked from the controlled entity's current
world cell against the captured native terrain, and only a clear direct ray is
accepted. The resulting native route buffer contains the target and its
duplicate final destination. The original 21-cell list is no longer the
normal-command allowlist.

The terrain sample covers 676 cells at `[54,64,80,90]`; its blocked flag comes
from the native world-grid query (`0x100 << ((x & 1) + 2 * (y & 1))`). Direct
diagonal quadrants: southeast start command, northwest retarget while moving,
then northeast and southwest commands after arrival. A blocked terrain
destination is refused without changing the actor. Unknown terrain outside the
patch is refused. Screen-to-world conversion uses the independent camera
origin; the recorded camera stayed at `[176,294]` while the native entity
reached distinct positions.

`evidence/scenarios/slot1-rl5-terrain-routing.json` contains terrain and
independent native route/arrival observations. Runtime code uses its captured
bounds and blocked-cell set; it calculates direct-ray decisions and position
updates, never feeds recorded routes or positions back as movement input. The
actual `GroundMovement` controller still uses the recovered tick, turn,
velocity and float-position rules.

Native terrain supports indirect paths too, but the recovered model does not
yet match them: for `(73,81)->(58,68)` the native route used
`[(70,76),(62,72),(58,68),(58,68)]`, while the prior port candidate differed.
Normal gameplay therefore rejects that indirect route instead of applying a
conventional planner or claiming native parity. No pathfinding is used for
normal movement.

The button **Enable frozen native occupancy control (SW routes only)** loads
the separate `evidence/scenarios/slot1-rl5-route-world.json` synthetic
occupancy input. It records the 9-cell ID1 footprint and an explicit synthetic
ID3 control at `(73,79)`, not a naturally observed NPC. Normal terrain-direct
commands do not load or consult that frozen occupancy. This optional test
control retains the separately exercised bounded southwest replanning route;
disable it before ordinary direct movement.

The frozen test-control route model is not general pathfinding parity: other
native visibility branches and planner modes, dynamic actors, route-buffer
full, repeated occupancy recovery (including the second-retry float reset),
collision dynamics, formation, other actor simulation, camera following,
native animation and save loading remain unsupported. Terrain and occupancy
marks are visual aids; movement changes the entity's world position rather
than nudging its sprite.

`slot1-rl5-route-comparison.json` remains independent regression data for the
frozen occupancy control, never route/position input. It records native seeds
and stable states for replanning, arrival, clear-return and clear-forward
controls. The calculated model is checked against those expected route
indices, destinations, actor/cell states, float positions, velocities,
headings, clocks and arrivals. Old `path_count` sample names are raw legacy
field labels; actor+0x550 is `route_initialized`, and actor+0x5D8 is the last
route-buffer index.

The recovered turn-before-walk phase holds world position. It advances the native
16-direction heading at34ms, including a separate completion tick, then walks
at53ms. Arrival switches to the71ms idle-clock phase, which continues between
commands. All phases use the native strict `elapsed > interval` test. The measured
anisotropic profile `(5.8333335,5.0)`, native instruction-order binary32 arithmetic,
float accumulation and nearest-segment-stop check calculate movement; arrival does
not snap to an invented exact floating cell center.

The initial command to `(57,69)` still moves entity1 from `(882,733)` to `(690,625)`,
with float `(690.5253295898438,625.2953491210938)`. Its30 retained samples begin
after the initial turn, so the regression aligns their walking-clock origin with
the recovered two34ms turn ticks. It does not equate mouse/network/frame latency
with actor ticks.

Positions are calculated, not replayed from those samples. `command_screen()`
converts the requested destination to a cell center and derives velocity from
the current entity position and recovered profile; `advance()` performs
float32 accumulation and the recovered arrival-distance check. Neither reads
`native_samples` or `native_arrival`. The frozen native positions are expected
results in `tests/test_ground_movement.py`; their processed clocks select when
to compare, not where to place the entity. A different admitted target verifies
that calculation stops before the original route's arrival.

camera movement never modifies entity world position. Actual native route
and clear-return comparisons cover63 stable processed states. Their expected
native positions are comparison data, not runtime route steps.

The native route world is opt-in, disabled at startup. In the route scope above
and only while enabled, direct targets must remain inside the original21-cell
corridor. The route finder may add computed intermediate waypoints outside
that target set because the native comparison observes `(72,81)` in the first
replanned forward route. Entity float, current cell and route index remain
separate state.

Run the complete project suite with `python tests/run_all.py`, including its
custom-script tests and coverage floors, then `python tools/validate_evidence.py`.
Suite regressions use distinct module names (`test_person_script_corpus`,
`test_script_parser_contract`, `test_shader_script_corpus`) to avoid colliding
with the standalone scripts under `replay/` during unittest discovery. Their
existing assertions and coverage floors are retained.
The evidence validator explicitly decodes committed Git state as UTF-8 on Windows.
An unreadable Git history fails closed; live-state lesson/high-water checks are
computed independently and still reject an empty or truncated lesson set.

Default scale is 1; `--scale 2` reduces the display while preserving the world
coordinate transform. The world viewport is 1024x720 inside a 1024x768 frame,
not the other modes' central-80% enlarged crop. `H/J/K/L` and pan buttons move
the camera only. Their manual 16-world-pixel step is PORT_ONLY; automatic native
camera following is not implemented. Arrow debug nudges are disabled here.

The actual viewer retains GUI modes, HUD/static previews and the original
direct-movement target behavior. `H/J/K/L` and pan buttons change only camera;
arrow debug nudges remain disabled for RL_5. The character-generator image
remains a limited visual proxy, not native world appearance or identity proof.

### PORT_ONLY viewport pan in other modes

The non-RL_5 modes have four separate pan buttons and `H/J/K/L` keyboard controls.
They apply a bounded central-80% crop resized with nearest-neighbour
interpolation after terrain, resource actors, and the viewer-designated port
sprite have been composed. The crop applies one transform to that whole world
image; it does not change actor/player coordinates or gameplay state. The
static HUD, captured dialogue, and Tk controls are layered in screen space and
remain fixed. Arrow keys remain the separate PORT_ONLY debug-player nudge.
The 16-frame-pixel step, crop fraction, and bounds are PORT_ONLY choices; this
control does not claim native camera parity or prove the port sprite is the
native controlled actor.


The `l1_3` and movement `rl_5` viewers also show a static `PORT_ONLY` HUD layer from
`scripts\\ui\\gpanel_new.scr`: visible bottom-band objects with script top
coordinates `>= 630`, their recovered rectangles, and the first exact-size
declared bitmap as an asset sample. Image-state selection and mismatched
dynamic control art (including slider position/value) are omitted. The
viewer’s opaque bitmap placement and rectangle outlines are not native
transparency, stacking, hit-test, or action semantics. The native slot0
post-load capture is a visual reference only; this is not saved-state parity
and does not conflate slot0/L1_3 with slot1/RL_5. `l93_4` remains
`PORT_ONLY` and does not receive this HUD layer.

`python -m replay.input_play --play l93_4` exposes the existing PORT_ONLY
outside-to-placement walk and level-wide text-candidate panel. In all viewer modes,
`V` or “Show inventory preview (PORT_ONLY)” toggles a static `inv_gui.scr`
grid preview. Its 55px slot tiling is STRONG_INFERENCE, not an exact native
divisor proof; item art is shown in a separate sample strip and is not player
inventory. Ownership, equipment, selection, and native item-click semantics
remain UNKNOWN. Arrow input and the `l93_4` movement/proximity/text joins are
PORT_ONLY. The headless `--smoke` remains pinned to record-backed `l1_3`
checkpoints and exits without launching GoldenLand.

For levels with SEF `scr_inv` entries, such as `l6_2`, `--play l6_2` adds a
“Show SEF inventory preview (PORT_ONLY)” button. It renders `trade.scr` object
rectangles and one resource-art state per object, then lists the first SEF-
linked `.inv` rows as raw IDs and numeric tuples. This resource join does not
establish that the person is a merchant or that rows are owned/current stock.
Numeric-field meanings, ownership, selection, price/quantity, and buy/sell
transaction behavior remain UNKNOWN; static art state/compositing is PORT_ONLY.

## Read-only spell-effect frame preview

From either main viewer mode, “Preview BoilingBlood effect frames
(PORT_ONLY)” manually selects among the 25 composited 200×200 resource frames
from `magic.pak`. It does not play native timing, cast a spell, select a
target, apply damage, or change world state; those behaviors remain UNKNOWN.

## Read-only save slots

Every viewer mode exposes “Browse save slots (READ_ONLY / PORT_ONLY)”. It reads
numeric `slot*.sav` files from the configured authoritative game `Saves`
directory through `save_reader.py`, and renders the static button art declared
by `save_load_menu.scr`. The browser shows each filename, its verified
`BT_SCRN` world tag, the count and raw names of verified `BT_PNAME` records,
and a `STRONG_INFERENCE` resource-scene candidate where exactly one
length-prefixed record name appears 12 bytes before the single `BT_VARS` marker
in `BT_SCRN`. Slot0's candidate `L1_3` matches the observed native post-load
scene; candidates in other slots are not independently native-verified.

When a matching packaged `.lvl` resource exists, “Preview packaged scene
(PORT_ONLY)” renders that resource scene only. It does not reconstruct saved
position, changed actors, inventory, or world state. The browser does not
implement native slot selection, load, save, timestamps, mutation, or any other
world/party fields.
