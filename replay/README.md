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
It renders resource-backed actors with the port player sprite. “Start admitted
Kotar (packaged initial world state)” evaluates the compiled initial entry and
calculates phrase `0x40A2`, reply `0x3551`, and presentation ID1. Three numeric
world inputs are parsed from explicit `int` declarations in packaged
`scripts\dialogs_special\zlato_vars.scr`, independently checked against no-reply
native samples. Native admitted reset supplies LastPhrase0, LastAnswer0 and
Server generation0; actor/client admission remains explicit and the blank Client
cache stays a PORT_ONLY bootstrap.
“Dismiss unanswered initial Kotar page (PORT_ONLY; audio may continue)” is
available only on the still-open calculated first page, before a reply is
selected, while delivery and both presentation generations remain synchronized
and the page has no state, item, quest, party, policy, or close effects. It
clears only the viewer presentation and retires that calculated delivery at the
next generation; it does not invoke `D_CloseDialog`, select `0x3551`, roll back
the session, stop the asynchronous DARE stream, or claim native cancellation.
The existing Start control then re-resolves the packaged initial inputs in the
same session, preserves its owner/quest/diary/clock state, and continues the
presentation generation. Repeated dismiss/re-entry is allowed. Earned closes,
later pages, retained repeats, stale callbacks, and changed scenes cannot use
this action; ordinary native cancellation and audio-stop semantics remain
unknown.

The strict entry graph now resolves through the placed `L1_3.P1_Kotar`
record's SEF `scr_dialog`, after checking the matching entity/key pair in the
guarded `RS_StartDialog` call in
`levels\\single\\l1_3\\scripts\\core.scr`. That authored source-to-port-consumer
binding is `PROVEN_STATIC`; the viewer's explicit start control remains
`PORT_ONLY`. The source also conditions this call on `MainQuest==0`, `dialog1==0`, and both
Kotar and Hero existence; the port binding does not execute those script gates.
It establishes neither native call execution, a BLK_MDSC placement join, nor
natural player interaction.
Evidence: `evidence/product-iteration-966.json` and
`runs/iteration966-actor-trigger-binding/gui/`.

The initial reply is a calculated `Choose 0x3551` control. All subsequent normal
headers and close generation are calculated; captured records supply independent
comparisons and known row/name bindings, never output bytes or generation IDs.
On the calculated phrase `0x31A7`, the port exposes two **port input**
buttons keyed by generated reply IDs and exact SDB text. The port passes the
chosen ID explicitly as `LastAnswer`; this does not reconstruct the native
callback or outgoing request. Both calculated full key sequences uniquely
match independent native type-12 records. Native selection `0x31AD` -> phrase
`0x31B3` is `PROVEN_RUNTIME`. The calculated `0x3AAD` -> phrase `0x3B2F` /
reply `0x3583` sequence also matches the independent farewell record and
screenshot, but its native click-to-ID association remains `STRONG_INFERENCE`:
the recorded farewell click was assigned to `0x3AAD` by row position and
branch novelty. That button is an explicit, calculable port input, not a
proven native selection mapping.
**Numbered dialogue choices (PORT_ONLY).** In the fitted `l1_3` Tk viewer, unmodified top-row `1` and `2` map to displayed positions 1 and 2, respectively, only when that exact current row is selectable; a nonselectable row is not skipped or renumbered. The labels identify these shortcuts as `PORT_ONLY`. Selection uses the current page's generated reply ID and the same guarded callback/epoch path as the visible choice control; unavailable or stale pages, other digits, modifiers, editable focus, secondary-window focus, and held-key repeats do not select another reply.

In the ordinary `rl_5` viewer, the same unmodified top-row keys are available
only on the active, synchronized calculated Zemfira page while the mover is
settled and the current primary-viewer context is valid. The visible hint is
recomputed from the current displayed position: the initial page exposes row 1
(`0x037C` → reply `892`) as `[key 1, PORT_ONLY]` and row 2 (`0x19F5` → reply
`6645`) as `[key 2, PORT_ONLY]`; row 3 has no hint. On the orders page, reply
`900` is row 1, so only key 1 is advertised and key 2 does not select it. Both
keys dispatch the current generated ID through the same guarded callback and
epoch as the visible choice button. Modifier, editable-focus, open-secondary,
wrong-scene, stale/closed-page, missing-row, and held-repeat probes refused
without changing dialogue or non-clock mover state. An isolated keyboard
dispatch-edge failure left the pointer path working; restoring the exact Tk
binding/callable restored the same key action. Actual Tk acceptance passed at
fitted scales 1 and 2 for the exercised initial-row/close paths. Iteration1420's
`code-0`/`code-1` close labels were not ally-policy codes; that run did not
exercise orders 4443/code1 and 4462/code0, acknowledgement 568, or stored-policy
readbacks.
Ordinary walking and post-walk re-entry passed. This remains calculated
PORT_ONLY behavior, not native key, actor, or reply-effect parity. Screenshots and
per-scale input/source/config pins are under
`runs/iteration1420-c094-keyboard/attempt4/`.
Iteration1421 completed the authored policy route in actual foreground-gated
Tk runs at fitted 1024×768 and 512×384. Pointer reply4391 opened generated
orders `[4394,4443,4462,4502]`; Win32 top-row2 selected 4462/code0 and,
after legitimate re-entry, top-row1 selected 4443/code1. Each generated
acknowledgement offered current reply568 and was selected through the current
page mapping. Named-member readbacks showed code0 `CMD_ALLY_DO_NOT_FIGHT`,
`NO_POLICY`, flag1 and code1 `CMD_ALLY_ALL_TARGET`, `POLICY_SET`, flag1.
The code1 AI outcome remains unsupported; code0's recovered flee branch is
not a runtime AI observation. The same-digit held-state direct handler probe is
not a physical-repeat claim; Win32 release/repress selected current reply568.
All refusal arms actually exercised passed except the original secondary-window
focus refusal remains unobserved: attempt2 reactivated the primary before input,
so the open-secondary case was a primary-focused exclusion, not secondary-focused
delivery. The verified r2 review supports groups1/2/4/5 at both scales and leaves
group3 partial. r3 requires observing the preview's actual focused widget/toplevel,
then restoring primary focus and releasing/repressing the same current digit.
Dispatch-edge restoration, pointer control, settled walking/re-entry,
checkpoint/pin invariants, and visible clean Quit passed.
These are calculated PORT_ONLY results, not native key, actor, or reply-effect
parity. Evidence: `runs/iteration1421-c094-policy-route/attempt2/`.

**Live companion/order readout (PORT_ONLY, RE-C095).** The ordinary `rl_5`
viewer shows a read-only `LIVE companion/order` label next to the checkpoint
status: current admitted roster membership for `L2_1.P143_Zemfira`
(present/absent with companion count) plus the stored order/flag from the
pure `AllyPolicyState.readback` (unknown order is explicit unknown, never
code 0; a missing flag is not evaluated, never flag 0; code1 AI consequence
remains unsupported; an absent member never claims an active order). The
label refreshes with the ordinary viewer refresh after authored effects,
Load/Restart publication; it never evaluates a decision, applies a command,
admits a member, or touches saves/checkpoints. Focused regression:
`tests/test_live_companion_order.py` (6 tests).
This is a Tk keysym mapping, not general physical-keyboard, scan-code or layout parity. Numpad keys, other scenes and native callback/wire semantics are unsupported. Iteration1246 directly observed native top-row `DIK_1`/`DIK_2` changing visible Kotar pages; Iteration1247 integrated the mapping in the PORT_ONLY fitted viewer. Iteration1248 exercised actual Win32 key1 at both scales; Iteration1249 observed Win32 key2 at scale1 but failed the visible Journal check before scale2. Iteration1250 completed the bounded real-Tk consumer route at scales1/2, including actual Win32 key2 on current row `0x31AD`, the existing pointer positive control, key-edge ablation/restoration/refusals, and the earned Journal opening/reopening. These calculated consumer results remain PORT_ONLY: no native callback/wire semantics, actor admission, general keyboard-layout parity or numpad mapping are established. Evidence: `evidence/product-iteration-1246.json`, `evidence/product-iteration-1247.json`, `evidence/product-iteration-1248.json`, `evidence/product-iteration-1249.json`, `evidence/product-iteration-1250.json`, and `runs/iteration1250-c059-joined-observer/attempt6/`.


On the calculated `0x31B3` page, the native screenshot anchors only visible
reply `0x31B4`. The viewer retains that choice and adds the resource-backed
`0x3AAD` row as a separate calculated **PORT_ONLY** button; neither its native
row visibility nor native selection is claimed. Selecting the existing `0x31B4`
port control calculates phrase `0x52` with replies `0x31B7` / `0x3AAD`, matching
the independent native type-12 record. At phrase `0x52`, both rows are captured
visible; `0x31B7` remains anchored, and `0x3AAD` is now separately enabled only
as calculated PORT_ONLY input.

In two independent fresh calculated sessions, choosing `0x3AAD` from either
context produced the same compiled-resource `0x3B2F` / `0x3583` farewell prompt.
That branch transition itself wrote no named state, item or deferred command,
and left the modeled fresh Hero owner unchanged. The existing `0x3583` choice
then calculates `L1_Svetlograd_s1_MainQuest=1`, adds item reference `1019`
(resource technical name `QST_1_0_51`) to the modeled current owner, queues
`road` / `road_1`, and requests close; money remains 1000 and
`L1_Svetlograd_n1_GetWeapon` remains 0. This is PORT_ONLY calculated behavior,
not a native result, and does not establish a bow/arrows grant or complete an
equipment route. In both UI runs, registration settles, then the existing
explicit repeat gate admits calculated page `0x3203` / `0x321A` with
`Kotar_povtor=1`, the same owner/item and no entry-side effects. This remains a
PORT_ONLY retained-repeat admission, not native actor/dialogue admission. The
Tk controls and settled outputs were exercised in both contexts; trace and
screenshots are under `runs/iteration974-kotar-early-farewell.json` and
`runs/iteration974-kotar-early-farewell-ui/`.

The native capture proves selecting visible row `0x3583` reaches a renderable
world frame and paired Type12 record ID 7 with zero phrase/replies. The
calculated `0x3583` choice uses the existing packaged terminal branch and
supported registration projection; local hiding is PORT_ONLY, with no native
Type12 close record. The captured name “Вертас” remains a fixture substitution,
not player-identity proof. Altered keys, unanchored outputs and mismatched
early-farewell contexts are rejected. `D` replays the initial page; “Quit
viewer” (or `Q`) exits.

The Client dispatcher passes each type-12 reply identifier to the row
renderer, which retains it. That static dataflow, the observed `0x31AD`
branch, and the staged native selections do not establish the hidden click
callback, outgoing submission, or native state update. The port maps explicit
button IDs directly to CScript `LastAnswer`. The bounded local flag, item grant
and quest registration are calculated; native input/writeback and general
quest semantics remain unsupported.

### Static global-map region labels (PORT_ONLY)

The existing **Open global-map preview (PORT_ONLY)** action renders the
packaged static map and names each parsed `region_names.scr` string ID through
the exact `sdb\user_interface.sdb` key/text table. Both resources are decoded
as CP1251; unresolved, duplicate, or invalid required text refuses the render
instead of substituting numeric IDs. The parsed source coordinates and IDs
remain unchanged.

When the required table is unavailable, the ordinary action shows a named
refusal before publishing a partial map; after recovery, the same action can be
retried. A successful map window is raised above the viewer.

This is a static viewer preview, not a native map implementation. The native
map-renderer lookup remains unknown; label font/placement and pin transparency
are preview choices. Current location, selection, routes, and area transfers
are not implemented. Iteration1407 records the package crosswalk and guarded
source restoration under `runs/iteration1407-c087-globalmap-name-join/`.
Iteration1408 records the player-visible refusal, same-session lifecycle, and
finite execution pins under `runs/iteration1408-c087-map-refusal/`.


### Settled Kotar checkpoint/resume (PORT_ONLY)

The calculated L1_3 viewer can write one supported Kotar session to a
project-local JSON checkpoint and reopen it in a fresh process:

```text
python -m replay.input_play --play --checkpoint-path runs/port-checkpoints/kotar-l1_3-v1.json l1_3
python -m replay.input_play --play --resume-checkpoint runs/port-checkpoints/kotar-l1_3-v1.json --checkpoint-path runs/port-checkpoints/kotar-l1_3-v1.json l1_3
```

In the first window, use the calculated admitted initial/farewell controls and
wait until dialogue, deferred registrations, and presentation are closed and
synchronized. Click **Save calculated Kotar checkpoint (PORT_ONLY)**. The
second command resumes only a settled L1_3 session in the supported
`closed_initial` or `closed_repeat` phase, with exact packaged-resource and
item-template identity checks. Active dialogue, pending requests, unsupported
owners/phases, corrupt data, and paths outside project_root or within immutable
inputs are rejected; the write is atomic. Resume rebases the process-local
monotonic tick, so viewer downtime is not charged under this PORT_ONLY policy.

At the same supported closed boundary, click **Load calculated Kotar checkpoint
(PORT_ONLY)** to reload the selected project-local path in the existing window.
The action reopens the configured resource archives, validates and prepares the
whole candidate before publication, then replaces only checkpointed owner,
script, quest/Journal, delivery, admission, and clock state. It invalidates old
dialogue callbacks and presentation-derived controls and refreshes an open
Journal/inventory view. A refusal leaves the live session and checkpoint file
unchanged. Loading never autosaves; a loaded `closed_repeat` remains consumed.
Scene/root, player position, camera, and other unrepresented world fields are
not restored or changed.

This is calculated viewer-session continuity, not a native `.sav`, actor or
whole-world restore, natural dialogue admission, or native item grant. Item
IDs remain raw; no bow/arrow identity or equipment behavior is inferred. The
closed-repeat terminal control remains disabled. C015's matched-Tk evidence is
under `runs/iteration964-kotar-differential/verified/`; the prior fresh-process
boundary/rejection checks are under `runs/iteration963-kotar-checkpoint/`.

### Restarting the calculated Kotar session (PORT_ONLY)

After a calculated L1_3 Kotar session settles at `closed_initial` or
`closed_repeat`, use **Restart calculated Kotar scenario (PORT_ONLY)** in the
always-visible primary action row. The action prepares the fresh Hero owner,
initial packaged declarations, empty quest/diary registrations, and clock
before replacing the earned session. Preparation failure leaves the existing
session unchanged and reports refusal. Success closes the old Journal,
invalidates stale dialogue callbacks, and retains the scene, player,
camera/viewport, fitted layout, presentation/cache generation, and single
clock poll. Then select **Start fresh calculated Kotar scenario (PORT_ONLY)**
to enter its initial page and earn the calculated state again.

This is a calculated viewer-session restart, not a native New Game, actor or
world reset, save/load, or proof of native callback semantics.

### Settled RL_5 checkpoint/resume (PORT_ONLY)

The calculated RL_5 viewer can persist two independent settled branches. The
`--checkpoint-path` option (or default `runs/port-checkpoints/rl5-v1.json`)
names slot 1. Slot 2 is a deterministic sibling with `-slot2` inserted before
the extension (default `runs/port-checkpoints/rl5-v1-slot2.json`). Both paths
use the project-output guard and remain calculated PORT_ONLY checkpoints.

The visible **Select slot 1** and **Select slot 2** controls show the selected
slot and both project-local destinations. Selection changes only the target
used by the existing Save and Load actions; it does not read/write either file,
load a branch, or change the live session. Save atomically replaces only the
selected slot. Load accepts only a settled, synchronized, closed-dialogue
boundary and applies the selected schema-2 checkpoint in the current window.
Candidate resolution or preparation failures—including malformed, truncated,
or foreign-source data—leave the live session, selected destination, and both
checkpoint files intact, so the same Load action is retryable after restoring
the input bytes. Successful loads continue through ordinary movement and
current-camera rendering; Load replaces only the PORT_ONLY session fields
represented by the checkpoint schema.

Use the visible **Refresh saved previews** action to inspect both project-local
slots at a settled, synchronized, closed-dialogue RL_5 boundary. Each row starts
as **Not inspected** and is populated only by an explicit Refresh through the
strict checkpoint reader and current packaged-resource identities. The
PORT_ONLY summaries show saved cell/camera, admitted companions, Zemfira's
stored order code/flag and dialogue overrides; they are not live state or a
guarantee that a later Load can prepare the saved position. Absence is shown
without creating a file; unreadable or rejected bytes replace that slot's old
summary while the other slot is read independently. Refresh does not select,
load, save, restart, or change the live session. Load always rereads and
validates current bytes, even if a slot changed after its preview.

The CLI options below save slot 1 and resume an explicitly named checkpoint in
a fresh process. `--resume-checkpoint` neither selects that path in the viewer
nor writes it:

```text
python -m replay.input_play --play --checkpoint-path runs/port-checkpoints/rl5-v1.json --native-snapshot iteration1046-southwest-detour-command rl_5
python -m replay.input_play --play --resume-checkpoint runs/port-checkpoints/rl5-v1.json --native-snapshot iteration1046-southwest-detour-command rl_5
```

The checkpoint accepts only a closed dialogue and settled movement. It stores
the camera, world position/cell, admitted party roster, dialogue session
overrides and authored ally policies/flags. Restore checks the exact profile
and schema, duplicate keys, finite bounded values, roster membership,
position/cell consistency and the identity of the packaged archives, selected
RL_5 save, occupancy snapshot/id and admitted hero-name capture. Malformed or
foreign checkpoints fail closed before the viewer publishes session state.
This is calculated PORT_ONLY session continuity, not a native `.sav`, native
world restore, or evidence of native dialogue/AI behavior. It does not preserve
unmodeled owner, item, quest, diary or RNG state.
Iteration1417 attempt18 returned harness PASS at fitted1024×768 and512×384, but verified r3 review found original code1/no-flag slot2 B was overwritten before any ordinary Load; groups2/5 remained partial and the final comparison was stale. Iteration1418 attempt19 addresses that r4 gap: after absent-party A reunion/walk, ordinary Load/hash-joined original B before the writer fault, then retained the same-raw-hash retry under a separate version identity and bound final comparisons to consumed hashes before Restart/Loads. Attempt19 returned PASS at both scales (47 target-gated actions,305 gate observations and69 screenshots each; clean visible Quit/root/mainloop teardown). Verified r4 review accepted all five original C092 groups and closed the cycle COMPLETED (`reviews/review-RE-C092-r4.md`; verified bridge `20261030T002434Z-9ba8f2cd`). This accepts calculated two-slot RL_5 branching only, not native slots/save/world/input parity; see `evidence/product-iteration-1418.json`, `runs/iteration1418-c092-original-b-load/attempt19/acceptance.json` and both scale manifests.
Iteration1419 C093 attempt6 returned harness PASS, but its center-only row check left complete row visibility unproved. Attempt7 added whole-widget/viewport bounds assertions; all 18 checks per scale passed, and the screenshots show both summaries fully readable. The actual ordinary viewer returned PASS at fitted1024×768 and512×384. Both distinct saved documents were hash-joined to their displayed cell/camera/party/order/flag/overrides; Refresh preserved live state/render/selection/files, absent/corrupt slot1 cleared stale text while slot2 stayed readable, and exact same-path restoration recovered both rows. Load reread changed current bytes, then settled walking and calculated dialogue completed. Scale1/2 recorded214/43 target-gated inputs,789/276 gate observations and68 screenshots each; input abort was null, no errors occurred, and both visible Quit paths destroyed the root and returned the mainloop. Focused RL_5 checkpoint tests:19 OK; full suite:658 OK. Calculated PORT_ONLY only; no native parity. Evidence: `evidence/product-iteration-1419.json`, `runs/iteration1419-c093-saved-preview/attempt7/acceptance.json`, both manifests and full-row screenshots.

### Calculated placed Hero-owner checkpoint (PORT_ONLY)

With `--walk` (l10_1, l10_2, l11_1, l1_1, l1_2, l1_3, l2_1, l2_2_1, l3_1; derived in
help from `WALK_DESTINATIONS` ∪ `WALK_ANCHORS`) the same terminal starts at the declared
PORT_ONLY outside-reach player position with no page: `status` prints player
pixel/cell and the nearest packaged speaker, `walk <dx> <dy> [count]` performs
1..256 bounded `scene_render.Player` steps over the decoded level frame/void mask
(stop at the first fully blocked step; omitted count keeps one-step behavior),
`map` prints a fixed 13x13 PORT_ONLY footprint view (`@` current, `#` blocked,
`.` accepted) with a separate center-blocked field,
`route <speaker-id>` plans a deterministic bounded cardinal route on the same
12px footprint lattice and prints executable `walk` commands (zero steps at an
already-unambiguous goal; search limit is distinct from frontier exhaustion);
`go <speaker-id>` consumes that same plan as explicit product movement and prints
actual arrival or an unexpected blocked-stop with moved/requested steps, and
`open` resolves only the nearest speaker within the shared 6-cell rule; an
equal-distance tie prints `nearest=ambiguous` in status and `open` refuses.
At the l10_1 commander owner boundary, `save` writes a new schema12 walker-owner profile carrying the exact live walker XY; `load` and an explicit `--walk --resume-checkpoint` startup restore those coordinates page-free after strict owner/geometry validation. `checkpoint-info` also accepts the schema12 owner or schema13 companion profile under --walk and prints validated SAVED origin/XY/step, plus owner rows or companion roster/result/orders and explicit owner absence, without installing or adopting anything. At the closed l2_2_1 Zemfira companion boundary, walk Save uses a separate schema13 profile carrying the same schema8 roster/result/orders plus exact walker XY; Load and checkpoint-only startup restore both page-free, while schema8 documents keep their non-positional semantics. Existing schema3 documents remain non-positional. Remote `speaker` selection refuses in this mode. `travel` is supported for the
exact packaged l10_1<->l10_2 and l2_2_1->l2_1 edges: destination scene/player are
prepared and footprint-validated before the coherent session install. The l2_1
return entry 32,94 is refused because its footprint is blocked and the native
Server landing predicate inputs are unavailable, so no fallback landing is
invented. `save` requires the closed l10_1 commander or the journey P552 end within reach;
`load` requires the closed commander context and re-enters a resumed journey at
its exact packaged entry with no page. `restart` returns to the declared start
without publishing a page and without touching the checkpoint file. Player coordinates are a PORT_ONLY debug mover, not native collision,
pathfinding or actor admission; schema-3 restore does not rewind player XY.

`python -m replay.placed_terminal --level l10_1 --x 210 --y 125` can explicitly
save the earned calculated Hero owner at a closed/dismissed boundary with
`--checkpoint-path` (and `save`). The document is the port's own
`calculated-placed-hero-owner-closed-progress-v1` schema-3 JSON checkpoint; it
is not an original-game `.sav` and does not claim native save compatibility.
It records the raw owner rows (`kind`, `item_reference`, `amount`, `raw_flags`,
`stack_limit`), `world_level`, post-fill RNG state, committed dialogue
overrides, target/session identity and packaged-member fingerprints. Each row
is checked against its packaged `items\data\<ref>.itm` template and technical
SDB name before a fresh process publishes it.

A fresh process resumes with
`--resume-checkpoint <project-local path>` and opens the source-evaluated page
without replaying the saved item grant. Once a live calculated owner exists,
supported Hero `RS_GetItemCountI`/`RS_TestPersonHasItem` evaluator inputs are
derived from that owner's raw rows and technical names rather than from the
configured-save constructor counts; this is PORT_ONLY wiring, not proof that a
particular authored branch has yet been exercised. Inspect shows the same owner
rows and `resumed: true`; open/dismiss remains available. Loading while a page is open
refuses, and malformed, foreign, resource-mismatched or checkpoint bytes leave
the live session unchanged. This is calculated PORT_ONLY continuity, not a
native save, world restore, native inventory action or RNG claim.

`checkpoint-info` (no argument) inspects the **current** `checkpoint_path`
without loading it. At the original `l10_1` commander context it runs the same
strict schema-3 owner decoder against the actual packaged resources and session
inputs, then prints the guarded path, schema/profile, payload bytes and SHA-256,
saved level/target/area/seed, every stored raw owner row in document order and
every committed name/value in sorted order, explicitly labeled **SAVED, NOT
LIVE**. It installs no owner or overrides, adopts no path, does not set
`resumed`, opens or retires no page, and writes no file. Active-page or wrong
context, an extra argument, and missing/corrupt/unsupported/foreign/inaccessible
documents refuse without a success summary. The complete body is prepared before
its first byte.

### Calculated P551 quest-request route (PORT_ONLY)

The ordinary placed terminal also supports the authored P551 `l10_1_4` reply chain
`8004 -> 8008 -> 9732 -> 9734`. Reply `9734` records the packaged
`RS_QuestEnable(L10_money, hvarung)` and `RS_StageEnable(L10_money, L10_money_1)`
requests and commits `L11_Turbern_Capital_n3_GetMoney=1.0`; a later `open` shows
the authored follow-up page `5175` and does not duplicate the requests. This is a
bounded request representation: the native quest receiver/Journal effect is not
modelled, and no native admission, save or RNG behavior is claimed.

`quest-requests` (no argument) prints that carried ledger as an explicitly
**PORT_ONLY request diagnostic**: each stored record keeps its order and
1-based ordinal, exact command id/name and both literal arguments, with an
explicit `(absent)` for one-argument requests. For the P551 route it prints
`RS_QuestEnable(L10_money, hvarung)` and `RS_StageEnable(L10_money,
L10_money_1)` as two separate rows. An empty ledger prints an explicit empty
body, distinct from a malformed/unsupported record refusal. The command is
read-only and legal on open or closed pages: it evaluates no page, executes or
mutates no request, deduplicates/reorders nothing, changes no
admission/path/resumed/page state and writes no file. Extra arguments refuse.
The complete body is prepared before its first byte.

### Calculated P551 request-bearing checkpoint (PORT_ONLY)

At the original `l10_1_4` `(29,40)` context the ordinary placed terminal can
persist either closed P551 state with `save`: the fresh state (no committed
override, no requests) or the authored earned state
(`L11_Turbern_Capital_n3_GetMoney=1.0` plus exactly
`RS_QuestEnable(L10_money, hvarung)` then
`RS_StageEnable(L10_money, L10_money_1)`, in that order). The document is the
port's own `calculated-placed-p551-request-closed-progress-v1` schema-9 JSON
checkpoint. It binds the exact `l10_1_4` single-player `.sef`, dialogue member,
configured-save source and text, plus target/session identity. The `l10_1_4`
area has no `levels\lvl\l10_1_4.lvl`, so the exact packaged SEF is its level
source identity.

`--resume-checkpoint <project-local path>` validates the whole document before
publishing anything, then installs only the committed overrides and the two
request records before the ordinary `open`. A fresh process therefore resumes
the earned state at page `5175`, accepts the offered reply `8036`, and retains
both requests without replaying `8004 -> 8008 -> 9732 -> 9734`. An ordinary
load replaces a different live A/B state; save refuses an active page, a live
calculated Hero owner, stored ally orders, script-person moves, a non-P551
profile carrying requests, or a wrong context. Malformed, unsupported,
foreign or non-authored committed/request shapes refuse before any live state
or path moves. The writer is atomic over an existing target. This is
calculated PORT_ONLY request continuity, not a native `.sav`, native Journal,
quest completion, world restore or save-compatibility claim.

At the same `l10_1_4` context, `checkpoint-info` (no argument) reads the
current guarded schema9 checkpoint instead of loading it. It runs the same
strict decoder against the live configured resources/session/evaluation and
prints the path, schema/profile, bytes/SHA256, saved identity, every saved
request in stored order with its command id/name and both literal arguments,
and the saved committed value as **SAVED, NOT LIVE**. It can inspect saved A
while live B (or saved B while live A) before any Load, does not execute a
request or deduplicate it, and changes no live committed/requests/path/
resumed/page state or file bytes. Active-page, wrong-context, missing,
corrupt, foreign or unsupported-profile documents refuse by name. The schema3
owner inspection below remains separate.

### Calculated trade-purchase checkpoint (PORT_ONLY)

After the bounded Gryn item-325 purchase in an ordinary non-walk session,
`save` writes the port's own
`calculated-placed-trade-purchase-closed-progress-v1` schema-33 JSON
checkpoint. It carries the closed identity, the committed overrides, the
earned Hero owner (through the schema3 owner codec), the purchased market
(buyer/seller instance ids, both wallets, the captured instance, price inputs
and provenance) with its revision and receipt, and the carried quest/stage
requests in stored order. The pre-purchase market stays session-only and
refuses `save`/`load`; only a recorded purchase (revision 1 with a receipt)
is checkpointable, and `restart` still rewinds the live ledger without
touching the file.

`--resume-checkpoint <project-local path>` (or an ordinary `load` at the same
spot) validates the whole document before anything moves, then installs the
committed overrides, requests, owner and market before the ordinary `open`.
A fresh process therefore shows both wallets, the axe with the Hero and the
remaining Gryn instance; re-closing the trade and quoting or buying 325
refuses as no longer seller-owned with the ledger unchanged. This is
calculated PORT_ONLY purchase continuity, not a native `.sav`, world restore
or stock claim: it persists no quest diary, party, script moves or live
preview, and `checkpoint-info` reports the profile as unsupported.

In a `--walk` session the same ledger binds through `trade-bind` only at
that closed boundary after walking to Gryn; pre-input attach stays refused
(including `--trade-snapshot` combined with `--walk`). The purchase itself
is unchanged, walking continues afterwards, and `restart` rewinds the
ledger to revision 0. The schema-33 profile alone still cannot be saved
there because it does not represent walker position or scene.

The walking save combines both codecs instead: after the purchase, `save`
in a `--walk` session writes the schema-34
`calculated-placed-walk-trade-purchase-closed-progress-v1` document — the
schema-33 trade document plus the exact walker anchor (level, target,
destination entry start, XY, 12px step). `--walk --resume-checkpoint` (or a held `load`
in a walking session with no live market) restores the scene position, the
committed overrides and quest requests, the Hero owner and the purchased
ledger before any page opens; earlier schema-33 and walker profiles keep
their existing readers unchanged.

The captured ledger qualifies exactly two instances (324 with its captured
modifiers priced at 855, 325 plain at 280): `--trade-snapshot`
arms it at launch and it binds automatically at the closed trade boundary
only when the live scene (`l1_2`/`RL_5`), target and the preview's
person/position/inventory reference match the snapshot pins. A general
merchant assortment is still missing its input: the preview's packaged
`.inv` rows are template rows (identity and numeric ranges), not current
stock. Qualifying other instances needs the live per-merchant stock state
— current instance ids, amounts, durability and modifiers for this scene
and save state, read from the native trade inventory container or proven
by a native stock-generation rule. Until that input exists, every other
row stays a preview row, never an offer.

For a visited save the stock input exists in the save itself: slot8's
`L1_2` chunk carries the Gryn person record followed by 70 item records
whose fields match the captured runtime container 70/70 (runtime ids are
allocation-shifted save ids, +33 in that capture, and are never the join
key). `--trade-snapshot` therefore also accepts a project-local `.sav`
copy, decoded by `replay/save_merchant.py` into the same snapshot shape.
What remains missing is stock for levels the save never visited (no chunk
exists there): first-entry generation from the `.inv` template would be
needed, and that rule is not traced yet.

### Calculated earned-Hero inventory inspection (PORT_ONLY)

At the ordinary `l10_1` `(210,125)` commander page, the authored reply `7629`
earns the calculated Hero owner (money `(kind 18, reference 812, amount 1000)`
and `(kind 0, reference 532, amount 1)` `SWR_1_02_1`). The placed terminal's
`inventory` command lists the live owner's raw rows with technical and packaged
names; `item <kind> <reference>` selects exactly one owned row and resolves its
packaged name and description. Both commands are read-only and resolve the
whole response before printing, so a missing catalog member yields a named
refusal rather than a partial success. Money and item text come from the
packaged `sdb\items\lit_names.sdb` and `descriptions.sdb`; missing, duplicate
or blank text is reported as unavailable, and none of this is a
native-confirmed name, category, slot, equipment or item action.

### Packaged atlas command (PORT_ONLY, read-only)

The ordinary terminal's `atlas` command prints the packaged global-map text the
game already ships: the region IDs, coordinates and exact keyed texts from
`scripts\globalmap\region_names.scr` joined to `sdb\user_interface.sdb`, plus
the separately keyed level pins from `scripts\globalmap\pictures.scr`. The
current session level is printed with its exact case-insensitive pin when one
exists, otherwise the output says there is no exact pin; the command never maps
a region to a level, converts pin coordinates to screen coordinates, marks a
discovery, or changes travel. All required reads are staged before the first
output line, so a missing, duplicated or blank required text is a named refusal
with no partial atlas. The output is read-only and leaves the supported session
model and checkpoint bytes untouched. Before an
owner exists the commands report unavailable and never expose configured-save
counts as owned records. Existing schema3 owner save/resume restores the same
owner for inspection in a distinct process without replaying `7629`; a
checkpoint never stores a second inventory ledger.

### Same-level placed-speaker handoff (PORT_ONLY)

The ordinary placed terminal also exposes `speakers` and
`speaker <x> <y>` for packaged same-level placements. `speakers` lists the
exact person id, position, display name and authored dialogue member resolved
from the level `.sef`/sibling `.sdb` and `scripts.pak`; selection is only a
PORT_ONLY admission and never claims native proximity or movement. `speaker`
is accepted only at a closed boundary and publishes the resolved candidate
transactionally: an absent/ambiguous/active target or a publication/source
failure leaves the old target, page, owner, committed overrides, quest requests,
presentation and delivery unchanged.

On `l10_2`, `speaker 158 283` selects `L10.P543_Anarchists_Agent` (page `7741`);
reply `7742` is the authored paired item move. On `l10_1`, `speaker 32 52`
selects `L10.P548_Suburb_Starosta`, page `7817`;
reply `8391` reaches page `1601`. The real `7629`-earned Hero owner and its
`812/1000` plus `532/1` records remain available through `inventory` and
`item`; returning with `speaker 210 125` restores the commander target. The
switched target deliberately refuses the owner schema3 `save`/`load` profile;
return to `(210,125)`, dismiss, and use the existing accepted checkpoint path.
No checkpoint schema is expanded, no owner is rebuilt, and no native item,
quest, movement or save parity is claimed.

### Graphical l10_1 commander session (PORT_ONLY)

`python -m replay.input_play --play l10_1 --scale 1` admits a PORT_ONLY player
at the packaged commander cell `(210,125)`; `--scale 2` uses the fitted half-size
presentation. This is an explicit port start, not native player identity.
`P` / **Open nearby person** resolves the nearest packaged person from the
current player pixels. Offered reply `7629` (row 2 on page `7807`) earns the
calculated Hero owner and page `8390`; `V` opens its existing inventory/details.
The shared `replay/placed_session.py` transaction is used by both GUI and CLI;
the terminal adapter still unconditionally refuses a Tk-imported process.

Escape / **Dismiss** closes the page; ordinary arrows can then walk away/back.
**Save Hero session** and **Load Hero session** use strict schema3 at the
closed, settled original l10_1 commander profile within reach, with inventory
and secondary windows closed. Loading never moves the player or camera.
Use `--checkpoint-path runs/<name>.json` for explicit Save/Load, or
`--resume-checkpoint runs/<name>.json` in a fresh graphical process.
These JSON files restore the supported owner/committed session only, not the
native world. Native proximity, actor identity, RNG and save parity are unclaimed.
Dismissal and authored closure retire both the shared delivery and presentation
with the same clear header, keeping their generation caches synchronized.
The shared transaction now prepares every fallible effect first (accepted
writes, deferred requests, prepared owner) and calls the fallible clear before
installing any of them, so a `retirement did not clear the presentation`
refusal leaves the page, closed kind, owner, overrides, request diagnostics,
delivery/presentation handles and the selected checkpoint exactly unchanged; the
same ordinary command then retries in the same process and closes once.
Iteration1726 exercised real gated writers and separate fresh readers at fitted
1024x768 and512x384: exact item532 details, walk/reentry, changed-state Load,
publication-fault retry and visible Quit with no Tk timers left. Fresh readers
did not replay7629 and accepted a new authored change after restoration.
Iteration1727 reproduced the earlier premature-mutation defect in
foreground-free children (commander close leaked the closed kind, the
effectless end dropped its page before retiring, and the P551 close appended
both diagnostic requests before refusing) and re-ran the same four routes
after the repair. Those four fault children ran without the failing desktop
sink, so their empty attempt lists are not an abstention proof; only the two
guarded fresh/EOF children, the empty suite-level sink log and the 11 positive
controls (Tk, grab and the five Win32 input/focus entries) carry that claim.
Iteration1728 verified the remaining travel/speaker/save/load refusal pairs the
same way and pinned the travel-source and reader-edge retries.
An explicit `restart` is accepted only at a closed boundary: it discards live
progress (owner, ordered script-owner moves, committed overrides, diagnostic
requests, entry/resume state, presentation and delivery), accepts a fresh
calculated opening at the invocation's declared level/target/area, and leaves
the current checkpoint path and all file bytes untouched. It returns to the
invocation identity even after `travel` or `load`, is CLI-only, and is not a
native New Game.
Save/Load refuse open pages, visible inventory, foreign speaker profiles and
live quest/stage requests that schema3 cannot represent. These requests remain
diagnostics, not a recovered native quest receiver or general world-save state.
A closed boundary reached through a packaged travel edge uses the separate
travel-aware journey profile (`schema 5`,
`calculated-placed-hero-journey-closed-progress-v1`, Iteration1729; schema 5 adds
the script-owner block in Iteration1736). Its identity
stores the current level, target and the exact packaged entry
(`name/x/y/direction/source_level/script_name/target_level`) plus the calculated
Hero owner and nonempty overrides; resource fingerprints bind the destination
`.lvl`, the selected person's dialogue member, every exact
`levels\<source>\scripts\<edge>.scr` copy, the configured RL5 save and the phrase
table. Schema 5 additionally stores the ordered non-Hero item moves this run
applied (`script_owners`, person -> packaged technical name -> amount); decoding
accepts only names that still exist in the packaged `tech_names.sdb`, so a
document cannot invent an owner row. Load rebuilds the route from current packaged resources — the edge must
still be the single packaged edge between those levels, its entry must resolve
to the stored cell/facing, and the stored target must still be exactly one
packaged placed person — before anything live moves; the endpoint is bound to
those resources, never to the document's strings. The graphical `l10_1` session
deliberately refuses this profile (`this consumer cannot load a travel-aware
journey checkpoint`) so it can never re-place its displayed scene/target, and
the guardian/schema3/owner profiles keep their existing meaning.
Iteration1729 exercised one ordinary writer/fresh-reader pair through real
commands: earn `7629`, commit `L12_Colonel_povtor=1`, travel `L10_2`, read P552
page `1620`, reply `3285`, save `2006` bytes, then change the live journey
(reverse travel, commander `7644`, reply `7645`) and ordinary `load` restored
`l10_2/(247,129)/L10_2_e_L10_1` with the owner and `povtor=1`; a distinct fresh
process resumed the same bytes before publishing, opened page `1620`, and
continued through reverse travel and `7645` to `povtor=2`.
Iteration1736 bound the first authored outgoing Hero action and implemented its
missing dependency: the `l10_2` placed `L10.P543_Anarchists_Agent` at `(158,283)`
authors a paired move (Hero `MON_1_0_1` -5 and the agent +5) whose pages are gated
only by the `LastPhrase`/`LastAnswer` chain. The shared transaction now prepares
and installs both edges together: the Hero row moves by the packaged amount and
the named script person gets its own ordered ledger row. The `owners` command
resolves each stored row (person -> packaged technical name -> amount) to the
packaged `tech_names.sdb` reference and the exact `lit_names.sdb` /
`descriptions.sdb` literal name and description (or a truthful `unavailable`
field when the localized record is absent); it remains a read-only calculated
executed-move ledger and makes no NPC-stock, price, native-owner or chronological
history claim. `inspect`'s `script_owners` shows the raw ledger. The owner/guardian
profiles refuse to save while that ledger is nonempty, because only schema 5
represents it. Earlier synthetic Tk events are not acceptance.

### Packaged cross-level round trip (PORT_ONLY)

The ordinary placed terminal exposes `exits` and `travel <target-level>` for
packaged SEF trigger/script `WD_LoadArea(level, entry)` edges. `exits` shows
the exact script, target and resolved named entry cell/facing; `travel` is
accepted only at a closed boundary and changes only the session's level and
entry input, never the Hero owner or committed variables. The entry is a
spawn input, not an actor: `speakers` and `speaker <x> <y>` remain the explicit
PORT_ONLY conversation admission. Destination Save/Load must refuse while the
strict checkpoint profile is switched; return to `l10_1(210,125)`/`RL_5` and
use the existing schema3 profile.

A closed, nonwalking repaid P552 visit uses one additional bounded profile
(`schema 24`, `calculated-placed-debt-repaid-closed-progress-v1`, Iteration2252).
It stores exactly `L10_2 (247,129)` with the `L10_2_e_L10_1_4` entry, Hero
`812×1495 + 532×1`, the sole P543 `MON_1_0_1=5` recipient, the two authored
`L11_Turbern_Capital_n3_GetMoney=1.0` / `L11_Kredit_man_povtor=3.0` scalars and
the exact ordered `L10_money` request pair. Neither the journey schema nor the
P551 request schema can carry that combined state, so this profile is admitted
only after Ketil's reply 2129 closes; held `load` and a fresh
`--resume-checkpoint` restore the same document and publish the source-backed
16934 `[16935]` continuation without reapplying the grant.
The production Journey panel also consumes this profile. `input_play --play
l10_2 --resume-checkpoint <schema24>` recognises the closed document, opens the
nonwalking `L10_2 (247,129)` session and exposes the same 16934 `[16935]`
continuation; the panel's visible `Load journey` control replaces a plain
`l10_2` session only at a closed boundary, and `Save journey` writes schema24
only after the page closes. The panel renders a static packaged frame and opens
the restored target through `session.open()`; no debug walker, scene/player
repositioning or native occupancy claim is introduced.

The same panel can earn the repayment from an ordinary unloaded session. The
`l1_3` launcher's nonwalking debt Journey opens `l10_1(210,125)` with
`allow_tk=True` and no walker. Visible speaker admission, page replies and the
exit selector drive the authored Commander → P543 → exact SEF `l10_1_4` → D551
→ P552 chain without scene or player movement. SEF-only `l10_1_4` uses an
explicitly labelled source-bound terminal frame with no marker geometry; real
`.lvl` failures still propagate. Travel uses the exact packaged edge script
under the shared rollback, open-page travel refuses, and the closed visit is
Saved through the same strict schema24 path.

The supported route is `l10_1` edge `tg_exit_L10_2.scr` → `L10_2` entry
`L10_2_e_L10_1` `(26,277)` direction7, destination speaker
`L10.P552_Debtor` at `(247,129)` page1620 reply3285, then reverse
`tg_exit_L10_1.scr` → `L10_1` entry `L10_1_e_L10_2` `(223,66)` direction3 and
commander `(210,125)`. The real7629-earned owner remains available throughout.
No native trigger/proximity/movement, actor spawn, world-save or general travel
graph claim is made.

`travel <target-level> <script-name>` (Iteration1911, RE-C194) adds optional
exact source-exit selection in that SAME command and authority. The script
token is exactly what `exits` prints (e.g. `tg_exit_L10_2.scr`), compared
case-sensitively with no substring/casefold guessing. It must name an outgoing
packaged edge of the CURRENT level AND that edge must lead to the target; the
edge's own `WD_LoadArea` entry is then resolved to the named `points_entrance`
record. Same-basename scripts in other levels are not candidates (their entry
names differ, e.g. `l10_1` `tg_exit_L10_2.scr` → `L10_2_e_L10_1` versus
`l10_1_4` → `L10_2_e_L10_1_4`). An unknown/foreign script, a script that leads
elsewhere, or a wrong arity refuses before any state change; bare
`travel <target-level>` keeps its unique-edge semantics. The packaged graph has
no parallel same-source/same-target edges, so no such ambiguity is claimed from
the packaged data. Success output now also prints the selected `script=`.

One nonwalking edge is additionally admitted without a destination `.lvl`:
`l10_2` `tg_exit_L10_1_4.scr` → `L10_1_4` entry `L10_1_4_e_L10_2` `(52,60)`
direction0. The destination is a single-player SEF-only area; travel validates
that exact entry plus the packaged `L10.P551_Debted_Woman` placement `(29,40)`,
its `l10_1\l10.p551_debted_woman.d551.age` script and resolved dialogue member
before moving the live level. This is a single source-pinned exception, not a
general SEF-only destination policy; walking still requires the destination
scene `.lvl`. After travel, select the woman with
`speaker L10.P551_Debted_Woman` to play the authored debt route.

### Restarting the calculated RL_5 scenario (PORT_ONLY)

At a settled, synchronized, closed-dialogue boundary, use **Restart calculated
RL_5 scenario (PORT_ONLY)** to replace the current RL_5 session in the same
viewer with a privately prepared candidate from the current configured
movement, packaged party admission, save rows and calculated initial
Zemfira page. It is not a native New Game or world reset.

Restart does not read, write, load, or delete either slot, and leaves the
selected destination unchanged. The existing Load action can restore either
saved progression after selecting its slot. Active dialogue, unsettled
movement, or failed candidate/configured-input preparation refuses before
replacing the session; correcting the cause permits retrying the same action.
Old dialogue callbacks are invalidated at publication.

After restart, the ordinary current-camera marker opens the fresh calculated
page; authored choices and ordinary walking remain available. This is
calculated PORT_ONLY session behavior, not native world, actor, or save parity.



Captured incoming pages pass through `interaction.DialoguePresentation`.
Within this one presentation scope, an unchanged record ID updates the cache
mirror without replacing or clearing content. A changed ID updates both caches
before the full-dword `phrase == 0 AND reply_count == 0` test. That clear path
removes dialogue before any phrase/SDB lookup.

Native cache initialization/reset and cross-object scope are UNKNOWN; the
viewer's empty `None` seed is explicitly PORT_ONLY. Nonzero phrase / zero
replies takes the content path; zero phrase / nonzero replies is known not to
clear but its content semantics remain unsupported. The portable state marks
that case unsupported and retains its last supported display, not native parity.
The native Server-to-Client D_PlaySound handoff, audio mixing/spatial parameters,
linked-object cleanup, general Server VM execution, full player/quest/save
state reconstruction, and world-side effects outside the bounded calculated
subset remain unimplemented. One compiled dialogue reference can start a
PORT_ONLY DARE OGG stream; see below.

### Bounded compiled CScript dialogue execution

`cs_reader.read_cs()` applies the proven Phase-C link rewrite for tags 0–20,
48–50. Flat fields map valid indices (including index 0) to node-reference
tuples and normalize `0xFFFFFFFF` to zero. Tag 48's ordered `+0x18..+0x38`
children stop at raw zero or `0xFFFFFFFF`; out-of-range indices are reported.

`cs_dialogue.evaluate_supported_dialogue()` walks the l1_3 Kotar graph from
node 0 using the supported tag-49 continuation, tag-7 equality branches, and
convergent tag-50 wrappers. It calculates the observed
`LastPhrase=0x40A2`, `LastAnswer=0x3551` output and both supported replies from
phrase `0x31A7`. Unknown state, commands, node types, cycles, and
non-convergent operations fail closed. The supported D_PlaySound reference is
collected and, in the Windows viewer, can start a DARE OGG stream. The short
`Kotar\\line.ogg` to `sounds\\dialogs\\kotar\\line.ogg` join is PORT_ONLY:
the native Server context-to-host/Client resource handoff remains unknown.
The `Kotar_povtor = 1.0` tag-50 assignment is now applied only to the evaluator's
copied `script_state`, returned with the calculated page and carried into the
next calculated dialogue step; the caller's input mapping is not mutated. The
script node is independently crosswalked to a native runtime branch update
before the matching stage-1 Type12 record. No global-variable readback or
native mutation of `Kotar_povtor` is established. This is a calculated local
CScript value, not captured state or claimed native memory readback. Iteration
794 separately recovered the `RS_QuestComplete` pending-record consumer; it did
not close the `Kotar_povtor` variable-readback question.
`replay/dare_audio.py` loads the read-only baseline `dare.dll` in the Windows
x86 PowerShell host, starts a DARE file stream asynchronously, and frees its
temporary `runs/` resource after the worker exits. The bounded Kotar route
resolves the exact archive member and checks OggS bytes before dispatch.
Native volume, looping, spatialization, full command-string semantics, and
Server-to-Client linkage are not recovered; this is a playable port action,
not a native-parity claim. Non-Windows hosts or missing x86 DARE prerequisites
fail closed.
Iteration 780 reproduces this bounded UI path with
`python runs/iteration780-cscript-state/reproduce_viewer_smoke.py`; the actual
Tk viewer calculates and displays both the stage-1 page and the selected
`0x31AD` stage-2 page. `evidence/product-iteration-780.json` records the native
crosswalk, tests, screenshot hashes, and unsupported global/world effects. This
smoke opens the replay viewer only; it does not launch GoldenLand.


Generated keys and SDB text are independent of native type-12 content. Each
calculated output is matched to exactly one native record by its complete raw
phrase/reply key sequence; captured records provide only independent
validation, lifecycle IDs, and screenshot-gated row visibility. The selected
Hero grant is calculated against the current owner; the selected quest-enable
registration is also calculated. Full callback payload/native wire parity
remains unsupported. `RS_QuestComplete` is retained as an ordered deferred
request carrying its ASCII resource reference. The calculated quest consumer
now resolves it through the packaged technical SDB and projects admitted-root
completion, including preceding stage enables. This is not a recovered
Ivlis/world invocation or a complete quest VM; see the bounded contract below.
The calculated `0x31B4` result matches the native phrase `0x52` record. Its
two screenshot-proven reply rows resolve to exact SDB text, but only `0x31B7`
is selectable. Selecting `0x31B7` and then `0x31C9` calculates the native
`0x2A75` and `0x31CA` checkpoints under distinct Type12 anchor and exact row
text checks. The `0x3583` route no longer injects its captured clear fixture:
it calculates the bounded terminal effects described below.

### Native-supported RL_5 movement with terrain and snapshot-backed routes

```text
python -m replay.input_play --play rl_5 --output runs/<run-id>/movement
```

This mode initializes the measured slot1/RL_5 scenario, not a general save
loader. Native Server player record 0 identifies registered entity **1**; the
Client selected-entity ID independently joins that same reference.
`ground_movement.GroundMovement` owns its floating world position and
destination. It does not use the debug `Player.step()` path or move an image
in screen space.

Terrain comes from the verified 26×26 tile patch `[54,64,80,90]`. By default the
`movement759-distinct-detour-command` occupancy snapshot supplies the native
actor IDs and their clipped 3×3 footprints; an explicit `--native-snapshot
<id>` admits another raw captured command-time frame from the same evidence
file (e.g. `iteration1006-northeast-detour-command`,
`iteration1046-southwest-detour-command`, or
`iteration1123-southeast-detour-command`), labelled as an admitted capture.
Normal play checks both terrain and that fixed occupancy map. Direct clear rays
remain supported in all four diagonal quadrants. If an otherwise direct ray is
blocked, the mapped native ordered-queue route search and waypoint compression
are used only while the compressed route stays inside a directionally
corroborated slice relative to the start cell: west/north (`x <= start`,
`y <= start`), east/north (`x >= start`, `y <= start`), west/south
(`x <= start`, `y >= start`), or east/south (`x >= start`, `y >= start`).
The fixed route buffer and duplicate terminal destination follow the observed
native layout.

The snapshot-backed indirect command `(73,81)->(55,70)` calculates
`[(61,76),(55,70),(55,70)]`, matching its independent raw native route and
arrival capture. The admitted `iteration1006-northeast-detour-command` frame
makes `(73,81)->(76,77)` an east/north indirect detour that calculates
`[(74,78),(75,77),(76,77),(76,77)]` and arrives at the native cell, float and
heading. The exact `iteration1046-southwest-detour-command` frame makes
`(73,81)->(59,83)` a west/south indirect detour, calculates
`[(60,81),(59,82),(59,83),(59,83)]`, and matches the sampled native route and
settled arrival. Each route is recalculated from its admitted occupancy snapshot;
route and position samples are validation data only. The viewer calculates the
queue, route, intermediate targets, timing and floating-point position updates
from terrain, occupancy and the requested destination. Camera origin remains
separate from entity position for screen-to-world commands. The viewer highlights
the terrain patch and shows the route to the controlled entity's actual world cell.

The Iteration1123 raw command-time frame records one ordinary mouse down/up
with entity 1 selected at `[73,81]`; world cursor `[918,760]` targets `[76,84]`
through the captured 3×3 footprint of entity 3 at `[77,81]`. The native
indirect route `[[75,84],[76,84],[76,84]]` matches the calculated route and
settled arrival `[918,760]`, float `[918.5780029296875,760.1158447265625]`,
heading 6. This is one matched southeast path, not broad southward coverage.

The four corroborated monotonic diagonal slices are limited to their direction
checks; compressed paths that leave those slices remain rejected. The
Iteration1123 southeast frame establishes one matched route, not arbitrary
southeast navigation. The old `(73,81)->(58,68)` iteration758 route remains an inference
under reconstructed occupancy: its raw occupancy frame was not retained. A
later raw native capture for the same target has different actor positions and
matches the calculated route for that captured state; it does not retroactively
prove the old frame. Unknown terrain, blocked terrain, unsupported occupancy
bounds and unknown route cases are rejected.

A route has three boundaries that are enforced separately. A route **from a
cell to itself** has no walkable waypoint, because the actor already stands
there: the planner answers it with no route rather than with a one-cell route
whose waypoint is the actor's own cell. When the actor has **reached its
destination cell**, the route is complete: the occupied cell that lies beyond
the destination is not entered and no occupancy replan is requested, matching
the retained native arrival samples, where the actor parks with
`next_cell == current_cell == destination`. A waypoint whose cell centre
equals the actor's own integer position has **no displacement** to walk, so it
fails closed through the module's existing `UnsupportedRoute` contract instead
of aborting the consumer with an internal assertion. Iteration1013 recovered
this from the retained failure
`runs/iteration1009-presentation/observed-mover-assertion.txt`, where the south
return `(76,68)->(76,77)` reached world `(918,697)` and then froze the viewer
with `moving=True`.

The button **Enable frozen synthetic occupancy control (SW routes only)**
loads the separate `evidence/scenarios/slot1-rl5-route-world.json` fixture,
including an explicit synthetic ID3 control. It is distinct from normal play
and must not be interpreted as a naturally observed NPC. Normal gameplay
does not simulate NPC movement, collision response, formation or following.
The optional control retains the separately exercised synthetic replanning
contract; disable it before ordinary movement.

Native camera-follow behavior, dynamic NPC simulation, formation and native animation remain unsupported. The RL_5 viewer has a separately labelled opt-in **PORT_ONLY** follow policy: it tracks the calculated selected entity in the unobscured ground band and clamps the camera to the scene bounds. This camera-only policy does not move or otherwise mutate world state. Terrain and occupancy marks are visual aids; movement changes the entity's world position rather than nudging its sprite.

Iteration1008 exercised that connection end to end in the actual viewer at
scales 1 and 2: follow enabled through its real button, the admitted
north/east detour `(73,81)->(76,77)` arriving at the native cell/float/heading,
then a supported direct extension north `(76,77)->(76,68)` that moves the
follow camera off its scene clamp (`y` `342 -> 303`). A subsequent command
issued from that moved camera resolves to the intended world cell `(78,68)` and
arrives at world `(942,616)`. Freezing the follow/current-camera connection at
the pre-extension origin makes the identical screen point resolve to `(78,72)`
instead; restoring it makes the same click correct. Camera `x` stays at `176`
because the captured scene is only `176` px wider than the viewport. Manual
pan still disables follow, and HUD-band clicks remain excluded.

Iteration1013 exercised the repaired movement contract in the actual viewer at
scales 1 and 2, with the admitted `iteration1006-northeast-detour-command`
world input and real clicks through the real ground bind. The already-supported
north/east detour `(73,81)->(76,77)` still arrived at the retained native
cell/float/heading, and the supported direct extension `(76,77)->(76,68)` still
arrived at the retained native float `(918.70947265625,617.557861328125)`. The
retained failing return `(76,68)->(76,77)` then completed instead of freezing:
the viewer's own movement tick kept rescheduling, no unhandled traceback
escaped into the consumer, the mover settled with `moving=False` and an honest
status, and a subsequent valid command still moved, animated and settled. A
rejected target clicked while the mover was active left the active
destination, published float and processed clock intact, and HUD-band clicks
still issued no command. The return's arrival float is **PORT_ONLY calculated**
recovery: the retained native capture covers the north/east detour and the
north extension, not a southward return.

`evidence/scenarios/slot1-rl5-terrain-routing.json`,
`slot1-rl5-terrain-detours.json` and `slot1-rl5-route-comparison.json`
provide independent terrain, native occupancy, route and arrival
observations. Frozen-control comparisons remain separate from normal
gameplay; neither evidence file feeds recorded routes or position samples into
the movement controller.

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

Default scale is 1; `--scale 2` reduces the display while preserving the world coordinate transform. The world viewport is 1024x720 inside a 1024x768 frame, not the other modes' central-80% enlarged crop. RL_5 camera follow is opt-in and disabled by default. When enabled, it centers the calculated controlled entity in the unobscured ground band (y<630) where map bounds permit; the compositor and ground-click conversion use the same updated camera origin. Manual `H/J/K/L` and pan buttons disable follow before moving the camera; re-enabling reacquires the selected entity. This is a PORT_ONLY view policy, not recovered native camera behavior. Arrow debug nudges are disabled here.

The ordinary RL_5 viewer keeps live movement/camera status, pan/follow controls, and Quit above the unchanged full-size scene. A visible vertical scrollbar and pointer-wheel scrolling are confined to the details pane below the scene, where explanatory notices, optional controls, and long read-only records remain accessible without displacing the scene or top controls. Unsupported ground targets retain a separate readable refusal notice while live mover status continues updating. These are PORT_ONLY desktop-layout improvements, not native UI parity. Arrow debug nudges remain disabled for RL_5. In RL_5 the controlled entity is no longer drawn from the character-generator bitmap; it uses the admitted resource-backed locomotion presentation described next. That bitmap remains the limited visual proxy in the other viewer modes, and it was never native world appearance or identity proof.

Iteration1009 replaced that static proxy for RL_5 with a resource-backed presentation driven by the mover's own calculated phase and facing. `replay/entity_presentation.py` decodes one admitted packaged family - `persons\l0.p1035_siger` (`animation\tb_stay.csx`, 5 rows x 12 columns; `animation\tb_go.csx`, 9 rows x 12 columns; plus the `.pad` action records) - through the existing sheet decoder and `pad_record` geometry. The viewer selects the direction row from the mover's reported heading, switches to the walking sheet while moving, returns to idle on arrival, and advances frames from the mover's own processed clock. It is driven from the existing `movement_tick` -> `compose_world_view` -> HUD/status path: `update(moving, turning, heading, clock_ms)` reports whether the displayed frame changed, and the visuals never write back, so route, occupancy, camera, tick and click-resolution behavior are unchanged. Absent or invalid admitted inputs raise at viewer start instead of substituting unrelated art. The Iteration1009 behaviour raised `archive is required` / `missing animation sheet` / `missing .pad action record` / `geometry disagrees`; the Iteration1015 cutover replaced that list with the chain resolver's `person script ... is absent` / `missing .pad descriptor` / `missing <role> animation sheet` / `binding mismatch` / `missing .pad action record` / `geometry disagrees`, and the running window displays the admitted family, the selected row/cell and the PORT_ONLY provenance. All of it is PORT_ONLY presentation: row order is row-major over the declared direction count, the pace is the PAD `duration_ms` field (a per-frame vs whole-animation reading is UNVERIFIED), the anchor is a feet anchor, and the family's association with the selected mover is admitted, not recovered native actor identity. Two further limits matter when reading that evidence. The entity is composited with alpha, so a semi-transparent frame pixel is legitimately blended with the terrain under it; a whole-frame pixel signature or a "packaged colors only" test is therefore not an acceptance mechanism (the harness compares the frame the producer feeds the display, and reserves exact pixel equality for pixels that must be equal). Iteration1013 recovered and repaired the movement defect that `runs/iteration1009-presentation/observed-mover-assertion.txt` had recorded as an unexplained failure. It was not a southward *indirect* route: the command `(76,68)->(76,77)` was admitted through the ordinary supported direct-ray path. The crash happened after the actor reached its destination cell - the post-publish occupancy check then asked the planner to replan around the occupied cell `(76,78)`, which is a route from the destination cell to ITSELF; the planner answered that self-route with a degenerate one-cell route whose waypoint was the actor's own cell, `_select_segment` computed a zero-displacement segment, and a bare `assert dx or dy` escaped `advance()` into the Tk movement tick, silently stopping it. Three boundaries now prevent it: the planner refuses a route from a cell to itself, the route completes at the destination cell without an occupancy replan, and a zero-displacement waypoint fails closed through the module's existing `UnsupportedRoute` contract instead of an assertion. Southward *indirect* routing remains unsupported and rejected, and the repaired southward return's arrival float is PORT_ONLY calculated rather than native-corroborated. Iteration1009 exercised the actual consumer in fresh Tk RL_5 sessions at scales 1 and 2 - idle, walking frames under a real north/east command, arrival idle, a changed-direction north command selecting a different direction row, and north-arrival idle - with exact displayed-pixel equality against an independent reconstruction from production state at every phase, plus an ablation that froze the producer and failed that same acceptance until it was restored. See `evidence/product-iteration-1009.json` and `runs/iteration1009-presentation/`. Iteration1015 (RE-C029) replaced the bare global family constant with an EXPLICIT, provenance-carrying appearance binding. `entity_presentation.AppearanceBinding` names the native person id, the family the chain must resolve to, the idle/walk state names and the binding's classification; `resolve_appearance_binding()` walks the NATIVE CLIENT CHAIN - person id -> `scripts\persons\<person_id>.scr` -> that script's `res_name:` key -> `persons\<res_name>\<res_name>.pad` plus `persons\<res_name>\animation\<state>.csx` - and verifies every step, so the binding is chain-resolved rather than merely named. A missing script, a missing member or a chain that resolves to a DIFFERENT family raises `PresentationResourceError`; the producer never falls back to another family, and `EntityPresentation` now refuses a bare resource name. The controlled actor's binding is published as `CONTROLLED_ACTOR_BINDING`, a clearly distinct PORT_ONLY admission: the native party body is engine-built and no person script names the party, so the PACKAGED-PERSON-SCRIPT ROUTE supplies no controlled-party-actor association - which is NOT a proof that the controlled actor has no native appearance at all, because the exact party body/component inputs remain UNKNOWN - and the family is reached through the chain from person id `l0.p142_siger` (person id `l0.p898_victor` resolves to the same family). The provenance the producer publishes (chain steps, exact member paths, byte sizes, SHA-256 digests) is checked against independent archive reads by the Iteration1015 consumer harness, which also proves that every frame the viewer feeds to the display is a crop of the BOUND package member decoded by the harness itself. See `evidence/product-iteration-1015.json` and `runs/iteration1015-appearance-binding/`.

### Participant bodies in the RL_5 skirmish (static, PORT_ONLY admission)

The skirmish draws the hero's `BT_HERO` placed children as labelled markers. `replay/participant_body.py` now resolves one participant's appearance through the client chain - the child's placement name is the person id, that script declares `res_name`, and the family carries the `.pad` and animation sheets - and decodes ONE standing frame (`tb_stay`, row 3 column 0, feet anchor centre-x/bottom-y). The binding is the FORWARD one (this child's person id -> its own script -> one res_name), so a family shared by several person scripts is not a refusal: the reverse count is kept as the diagnostic `family_scripts` field. Zemfira (`L2_1.P143_Zemfira` -> `L0.P1044_Zemfira`, 1 script) and Ilon (`L0.P357_Evil_Ghost` -> `L0.M14_Ghost_Guard`, 3 scripts) are both drawn, each from its own record and cell. The actor join is the save's own dynamic lit-name id; the label table and the standing row are PORT_ONLY. The hero's appearance remains the published stand-in binding (`CONTROLLED_ACTOR_BINDING`), and the RL_5 scene places no persons, so no body is drawn twice.

The Viewer's debug layer (supported-cell grid, occupancy, route, destination, on-image status text) is toggled by the `Debug layer` button or `g`, and is OFF by default in the RL_5 movement view: the clean scene keeps the HUD, the status rows and every control, and the same information stays in the status labels and the details pane. Hiding it changes drawing only - walkability, click conversion, camera, AP and target selection are computed before it. Unresolved participants keep their labelled marker in either mode.

### PORT_ONLY viewport pan in other modes

The non-`rl_5` modes have four separate pan buttons and `H/J/K/L` keyboard
controls. In ordinary fitted `l1_3`, an unmodified `j`/`J` keysym is reserved
for the guarded Journal action below; use the visible Pan down button for
downward pan. Other modes retain `J` as a pan key. Arrow keys remain the
separate PORT_ONLY debug-player nudge.
The 16-frame-pixel step, crop fraction, and bounds are PORT_ONLY choices; this
control does not claim native camera parity or prove the port sprite is the
native controlled actor.

### Bounded L1_3 movement on the sampled traversal domain (RE-C062 r2, PORT_ONLY)

The ordinary `l1_3` viewer constructs `l13_movement.L13Movement`: a calculated
mover on 23 sampled cells plus 3 admitted entry cells from the bounded slot0
runs of Iterations1262/1263/1270 (actor entity 22; evidence `product-iteration-1262.json`,
`product-iteration-1263.json`, repair `product-iteration-1266.json`, extension
`product-iteration-1270.json`). 22 directed sampled edges come from consecutive
distinct native samples, including the 1270 rally-continuation chain
`(291,86)`→…→`(294,89)` and commanded returns `(294,89)`→`(293,89)`→`(292,89)`;
the `(287,80)`→`(291,86)` entry is an unsampled gap and is not claimed. 2 admitted
command pairings (`(279,71)`→`(280,71)`, `(287,80)`→`(278,71)`) have observed
destination acceptance. Reverse legs, commanded-but-unrouted pairs and the `(287,80)`→`(282,76)`
sample gap are NOT claimed. Cadence reuses RL_5 scenario constants as explicit
PORT_ONLY policy (L1_3 cadence unmeasured); world↔cell geometry is the shared 12x9
mapping, verified exact for actor 22. No `NativeRouteWorld` reuse, no planner, no
occupancy model. Anything outside fails closed with `route_error`, preserving
motion/session state. Ground clicks route to the mover after the dialogue/HUD
guards; the 16ms tick advances it; the view draws the domain outline, entity dot
and destination marker. Native route parity is NOT claimed; trigger-dialogue
gating and the ESC-dismissal auto-move remain native-only observations.


The `l1_3` and movement `rl_5` viewers render a static `PORT_ONLY` HUD layer from
`scripts\\ui\\gpanel_new.scr`: visible bottom-band objects with script top
coordinates `>= 630`, their rectangles, and the first exact-size declared bitmap
as an asset sample. Iteration874's native runtime capture identified GPanel
object 5 at `(869,637,66,23)` by its `Журнал [J]` hover tooltip and confirmed
that a held pointer action opens the native Journal after dialogue is closed
(`evidence/product-iteration-874.json`).

The Tk consumer has a guarded action path for this exact control in a live
calculated `l1_3` session, with dialogue closed and no walk/scene transition,
inventory, or competing window. The path targets the existing calculated
session Journal without creating or consuming registrations; the labelled
Journal control remains available. Screen-space hits map through the actual
fitted image rectangle, not the clipped widget dimensions.

Native configuration binds physical `DIK_J` to `vk_diary_show`; Iteration1190
opened the native panel on a foreground key press
(`evidence/product-iteration-1190.json`). The ordinary fitted `l1_3` viewer
admits a `j`/`J` keysym from the main, noneditable window through the live-session
gate. Caps/Num/Scroll lock state is ignored; action modifiers and unknown state
bits fail closed. Refused J-like events are consumed rather than falling
through to pan, movement, dialogue, or another action. An existing Journal is
raised, never toggled or duplicated; key repeats therefore do not create extra
windows. This is a PORT_ONLY keysym mapping, not physical scan-code or keyboard-
layout parity; modal behavior is not claimed.

The fitted `l1_3` Tk viewer also publishes a move-only PORT_ONLY hint over this
control. It maps pointer motion through the actual fitted PhotoImage rectangle,
then resolves the unique key `0x0d` from the exact `sdb\\hints.sdb` member of
the configured `sdb.pak`; Iterations1182/1187 tie that key to object5's native
dispatch, and the packaged text is `Журнал [J]`. The viewer reopens the source
on each entry, so same-path source restoration is observed without a private
cache reset. Leave, widget exit, invalid/missing/duplicate source records, or a
blocked dialogue/inventory/secondary-window context clear or suppress only the
hint. The existing Journal click remains unchanged; hovering never dispatches
the action, plays audio, or mutates dialogue, diary, quest, owner, item, or
movement state. Tooltip placement and timing are PORT_ONLY; native font,
modal-layout, and timing parity are not claimed.

Iteration1159's real-Tk scale-1 attempt is retained as a historical failure:
the 4176x3132 `PhotoImage` was clipped by the 1924x910 label and no pointer
input occurred. Iteration1160's ordinary real-Tk acceptance is captured in
`runs/iteration1160-journal-fit-scale1-v6/` and
`runs/iteration1160-journal-fit-scale2-v2/`. On the same 1920x1009 Tk client,
the uniform fit factor is 0.24521072796934865: scale1 maps source 4176x3132
to 1024x768, while scale2 maps 2088x1566 to half-size 512x384. Both outputs
fit inside the measured 1920x1032 work area.

Actual pointer input opened the initially empty current-session Journal,
closed it without changing state, drove the admitted Kotar dialogue through
its visible reply controls (the 0x3AAD farewell is a calculated PORT_ONLY
branch), and opened the dated row `11.05.1124 Дорога в Марвию` through the HUD.
The diary registration and owner-item state were preserved on close/reopen.
Panning left the HUD screen rectangle unchanged and the same screen-space hit
opened the Journal without changing the world. Dispatch-only ablation refused
without mutation; the existing labelled Journal control still worked; the
restored HUD action succeeded on retry. Both runs ended through visible Quit
with normal return, root destruction, and zero callback or harness errors.
Each run retains its acceptance manifest and distinct screenshots.

Iteration1226 adds a separate PORT_ONLY route for source-pinned GPanel object 1
at `(12,639,63,21)` in fitted ordinary `l1_3`. Its click is admitted only with
the exact declaration, a live current owner, an unchanged scene, and no active
walk. It opens the existing calculated current-owner inspector, not the native
character sheet. Actual Win32 pointer clicks through the fitted Tk image at
scales 1 and 2 showed 1000 money and reference 812/amount 1000, then closed and
reopened the view without changing the owner records. Screenshots and manifest:
`runs/iteration1226-c056-gpanel-hud/`. This proves only the PORT_ONLY consumer
path; native callback identity, earned 1019/1 inspection, and final C056
acceptance remain open.

Iteration1229 reopens the configured `scripts.pak` path and reparses the exact
GPanel object1 declaration on every PORT_ONLY click. A controlled `Pak.read`
`KeyError` for `scripts\ui\gpanel_new.scr` refused the real click at both fitted
scales; restoring the original read path enabled a same-session retry. The
source archive SHA-256 was unchanged: no member was physically removed or
modified. This confirms source-read refusal/recovery in the calculated consumer,
not native callback identity. The six-route real-Tk run and input pins are
retained under `runs/iteration1229-c056-source-lifecycle/attempt4/`; evidence:
`evidence/product-iteration-1229.json`. Full C056 acceptance remains open.


For ordinary `l1_3`, secondary text now wraps to the measured client width in
the scrollable details pane; primary actions remain visible. The fit path is
gated to ordinary `l1_3`, leaving the existing `rl_5` layout unchanged. Native
Journal-panel parity is not claimed, and native active-dialogue/modal behavior
remains unverified. Except for object 1's PORT_ONLY current-owner route and
object 5's Journal path above, every other GPanel control remains inert; native
dynamic art,
transparency, stacking, and saved-state parity remain unsupported. `rl_5`
remains asset-only for this HUD action, and `l93_4` does not receive this layer.

In ordinary fitted `l1_3`, a pointer wheel over the details pane and its
scrollbar move only that pane; a wheel over the scene leaves it unchanged.
Scroll to reveal **Show inventory preview (PORT_ONLY)** when it is below the
visible pane. Opening it expands the calculated current-owner summary and record
rows; the supported row detail and normal hide/reopen control remain reachable
after content growth and shrinkage. This scale-1 observation is PORT_ONLY
presentation of calculated state, not native inventory layout or item-action
parity. Evidence: `runs/iteration1231-c057-details-navigation/attempt4/`.

Iteration1232 completed the C057 ordinary fitted-details route at scales 1 and
2 after a real resize regression was reproduced: the `l1_3` fitted image stayed
at stale dimensions when the viewer window changed size. The `display_fit_mode`
path now debounces top-level `<Configure>` events and refits to the live client
area without requesting focus during window-manager resizing; other viewer modes
are unchanged. Actual foreground Tk HWND resize/reflow and restoration, then
same-page pan, scrollbar drag/wheel navigation, owner summary and current-owner
detail (money 1000; kind `0x12`, reference 812, amount 1000), close/reopen and
visible Quit passed at both fitted scales. The owner/script/quest/diary/page
snapshot was unchanged; both original mainloops returned, roots were destroyed,
and cursor/foreground restoration and callback-error checks passed. The resize
is a PORT_ONLY viewer-layout result, not native UI parity. Evidence:
`runs/iteration1232-c057-pan-reflow/attempt13/scale1/` and
`runs/iteration1232-c057-pan-reflow/attempt14/scale2/`;
`evidence/product-iteration-1232.json`.

`python -m replay.input_play --play l93_4` exposes the existing PORT_ONLY
outside-to-placement walk and level-wide text-candidate panel. In all viewer modes,
`V` or “Show inventory preview (PORT_ONLY)” toggles a static `inv_gui.scr`
grid preview. Its 55px slot tiling is STRONG_INFERENCE, not an exact native
divisor proof; item art is shown in a separate sample strip and is not player
inventory. Equipment, item names, selection, and native item-click semantics
remain UNKNOWN; the decoded saved wallet is separate from those sample icons.
Arrow input and the `l93_4` movement/proximity/text joins are
PORT_ONLY. The headless `--smoke` remains pinned to record-backed `l1_3`
checkpoints and exits without launching GoldenLand.

### PORT_ONLY exact resource-level scene switches

The generic viewer exposes two explicitly requested scene loads: `l1_3` via
`tg_exit_L1_2.scr` to `l1_2`, and `l3_1` via `tg_exit_L3_2.scr` to `l3_2`.
Each switch requires one exact route, its packaged destination `.lvl`, and
the matching named `points_entrance` record. The L3_1 test loads the exact
2640x1980 L3_2 scene and entry `L3_2_e_L3_1` at cell `(24,154)`, direction
enum 7. The L3_1-to-L3_3 resource edge is present but is not exposed by this
two-route control; unavailable destination `.lvl` members also fail closed.

These are manual PORT_ONLY resource-viewer actions, not native travel. They
do not evaluate trigger proximity, native map dispatch, occupancy adjustment,
actor creation or repositioning, cell-to-pixel projection, or persistence.
The destination view intentionally has no player actor. Evidence and the
actual Tk smoke screenshots are recorded under
`runs/iteration914-l3-1-interaction/`; no GoldenLand process was launched.

`replay.item_catalog.resolve_item_icon(items_pak, template_id)` implements one
strict, data-backed resource join. A nonforeground read-only snapshot found
`QST_1_0_51 -> 1019` in the exact provider map used by the Server item-add
routine; `items\\data\\1019.itm` carries
`T_QUEST_ITEM\\QST_1_0_51.bmp`, which resolves to a decoded 30x30 image in
`items.pak`. The resolver validates the embedded ID and returns actual image
bytes. It does not create ownership or draw the image.

Iteration 893 extends the resolver with the saved-owner record consumer.
The exact 1,848-entry key/value provider crosswalk has 1,848 unique output IDs;
each ID has a numeric `items\\data\\<id>.itm` member whose embedded template ID
matches. Of those templates, 1,597 resolve to existing safe icon resources;
251 have no safe/usable icon path and stay visible as raw rows without art.
After loading a save's BT_HERO root `+0x10` owner group, “Show saved
owner-item records (READ_ONLY)” resolves each serialized `+0xa8` reference
as a template ID and displays raw kind/reference/amount plus icon where
available. This is a calculated saved-record view, not restored live
inventory, item names, slot placement, equipment, tooltips, or interaction.
The corpus proof and GUI evidence are under
`runs/iteration893-owner-item-template/`.

Iteration 959 integrates the active calculated `ScriptPersonOwnerBinding` into
that existing L1_3 inventory surface. The formerly blank inferred slot grid
remains empty; its separate “ART SAMPLES - NOT PLAYER INVENTORY” strip is
unchanged. A PORT_ONLY side panel refreshes from each current-owner record and
shows raw kind/reference/amount with art only when that exact template
reference safely resolves. Unsupported art keeps the row without substituted
images. In the actual Tk run, the visible initial owner was currency reference
812/1000 with no 1019; the calculated farewell changed the live view to the
additional 1019/1 once, kept money and fill RNG unchanged, and close/reopen
reproduced the same refreshed panel. An injected stale-render control displayed
the pre-farewell panel while the model already had 1019/1; the observing gate
detected it, then the original renderer was restored. The existing PORT_ONLY
destination control invalidated the owner and disabled this view. This is a
calculated-record presentation, not native slots/equipment or item action.
The complete result and actual screenshots are under
`runs/iteration959-calculated-owner-inventory/ui/`; native Game/DXWnd was not
launched.

Iteration 975 adds a guarded, resource-derived localized-name join to the same
live-owner inventory panel. For current-owner `(kind 0x12, reference 812)` and
`(kind 0x19, reference 1019)`, the exact `sdb\\items\\lit_names.sdb` record key
equals the template ID; its CP1251 bytes decode after XOR `0xAA` to `Деньги`
and `Браслет Алдана`. The resolver checks the allowlisted kind/reference pair,
unique exact key, raw bytes and decoded text. Unsupported or changed inputs keep
their raw row and show an unavailable-name message. The actual Tk panel renders
the names with installed Arial where available, alongside the existing raw
identity/amount and independently resolved artwork. The initial owner shows
812/1000; the calculated farewell adds 1019/1 once, and the reopened inventory
reflects the same live owner. A stale-render ablation is detected, and the
existing PORT_ONLY destination invalidation still removes the owner view.
The exact-key/name association is `STRONG_INFERENCE`; its UI is `PORT_ONLY`.
No native name lookup/use, native inventory parity, equipment category, slot,
or item action is established. Product record and actual screenshots are under
`evidence/product-iteration-975.json` and `runs/iteration975-item-name-ui/ui/`.

Iteration 988 adds read-only selection/detail for exact records in that live
current-owner panel. A unique key1019 in `sdb\\items\\descriptions.sdb`, decoded
as CP1251/XOR-`0xAA` and checked against its raw-byte hash, produces the text
whose content independently matches the Iteration987 native hover screenshot.
The native selector/source remains unknown; this is a single observed content
association, not generic native lookup. The actual Tk consumer shows the
packaged detail only after selecting its bound current-owner 1019 row; 812
remains a no-description control. Owner/row changes rebuild bound buttons,
stale owner/scene invalidation clears selection, hide/reopen preserves the same
record selection, and unsupported/corrupted inputs fail closed. These controls
remain `PORT_ONLY`; rarity, equipment category, modifiers and item
actions are unsupported. The production consumer screenshot and control smoke
are under `runs/iteration988-item-detail-attempt6/ui/`; exact resource and
native comparison are in `runs/iteration988-item-detail/detail-observation.json`
and `evidence/product-iteration-988.json`.

Iteration 1028 adds the item's weight to that same read-only detail view. The
weight is the fourth dword of the `.itm` stat tail, in the game's own 0.1 kg
unit (the tail's fourth dword equals the item record's `+0x14`), and the line
itself is packaged data: `sdb\items\itemdescparts.sdb` key 41, `Вес: %g кг`,
formatted with the template's own `%g` - so the 1019 renders the byte-exact
native line `Вес: 0.1 кг`. The value is computed, never a literal, and a
weightless item (the 812 money, zero units) shows no weight line; that
suppression is a `PORT_ONLY` choice, since the native money tooltip shows no
weight line but its detail panel did not render in the retained capture. Only
the bounded supported slice renders the line, and no inventory, equipment or
admission behaviour was added. The observing test is
`tests/test_ui_panel.py::test_item1019_weight_is_the_packaged_stat_tail_value`;
the real consumer is accepted at scales 1 and 2 under
`runs/iteration1028-item-weight-scale1/` and `runs/iteration1028-item-weight-scale2/`.


Iteration 866 ties the installed currency technical-name table to the
native provider: the 1,848 `sdb\\items\\tech_names.sdb` records use an
XOR-`0xAA` byte transform, and the complete decoded key/value map matches all
1,848 entries of the live metadata provider. `MON_1_0_1` maps to 812;
`QST_1_0_51` is the independent 1019 control. The alternate 555-entry
provider has neither exact key. `SavedWalletItem` now retains the serialized
`+0xa8` item reference, and `SavedWallet.count_reference()` sums matching
owned-item `+0xb0` signed amounts with native dword wrap, distinct from the
kind-`0x12` `money` property. Slot0 independently produces currency count
1000 and quest-item count 1, matching the Iteration 864 native inventory
capture. The compiled `money > 499` arithmetic would be true for that saved
wallet, but the viewer does not run the native dialogue: the active execution
context, exact actor-to-save association, and presentation entry state remain
unresolved. See `runs/iteration866-currency-provider/`.
Client.dll has three statically verified collection-row builders:
`FUN_120513b0` uses the receiver field `+0x1a0`, `FUN_120519b4` uses `+0x20c`,
and `FUN_12051fb8` uses `+0x208`. Each walks an active collection, resolves a
record, conditionally formats record fields `+0x54` and `+0x5c` with the fixed
`items\\res\\%s` prefix into row-child fields `+0x44` and `+0x48`, and formats
`+0xb0` when record `+0x34` exceeds one. These are field-use facts, not
recovered semantic names. The `param_1==0xd` path in `FUN_1203cfd0` obtains an
active entry, passes its `+0x10` and `+0x0c` fields to `FUN_12050e70`, and
refreshes row builders; that setter validates and stores the two collection
keys in receiver `+0x20c` and `+0x1a0`. This is static dispatch evidence only.
The parsed `.itm` icon string is not proven to populate either Client record
field. Runtime ownership, list placement, click/selection semantics and actual
panel appearance remain UNKNOWN. `python runs/iteration776-client-row-disasm/reproduce.py`
rechecks section-mapped bytes, the three row routines and both setter callsites.

Iteration 778 separates that `gpanel_new.scr` refresh path from the native
inventory UI owner. `FUN_120c9cc0` initializes distinct globals: `0x1211099c`
loads `gpanel_new.scr`, while `0x121109a8` loads `inv_gui.scr`. The
`FUN_1203cfd0` inventory branch (`param_1==0xe`, block `0x1203d890`) stores
selected-entry values into owner fields `+0x188`, `+0x18c`, and `+0x184`,
then calls `FUN_1205f74c`, `FUN_1205f148`, and `FUN_1205eb44`. Those builders
enumerate active collection records and create type-6 dynamic children; the
child index is stored at `+0x98`, item resource paths are formed from record
fields `+0x54`/`+0x5c` using `items\\res\\%s`, and quantity text uses `+0xb0`
when `+0x34 > 1`. Their receiver collection fields are respectively
`+0x188/+0x18c/+0x184`, with child-list fields `+0x178/+0x17c/+0x180`.
Dynamic property code `0x2a` is called with values `1`, `1`, and `99`;
semantics are not recovered.

This proves native static row population, not item ownership or an observed
inventory. The current `inv_gui.scr` object parser and 55-pixel slot tiling
do not map those three collections to script object IDs, and the row
hit-test/callback path remains UNKNOWN. Keep the static preview PORT_ONLY and
do not inject captured save state as computed native inventory. The bounded
reproduction checks the authoritative Client.dll hash and decodes the branch
from `0x1203d890`; starting at the function entry stops at an earlier RET and
misses this separate CFG block. See `evidence/product-iteration-778.json` and
`python runs/iteration778-inv-gui-rows/reproduce.py`.

Iteration 779 resolves only the native type-6 vtable dispatch for those row
builders. Slot `+0x6c` of type-6 vtable `0x12126d60` enters
`0x120456b0`, which dispatches property ID `0x2a` through table index
`0x2a - 1 = 41`; the entry at `0x12126c00` points to generic handler
`0x12045924`. That handler returns `0xffffffff` with `ret 0x0c`, so property
`0x2a` has no dedicated mutation arm in this binary. The purpose of the calls
and values `1`/`99` remains UNKNOWN; do not assign them item or UI semantics.
The bounded byte-level reproduction is `python
runs/iteration779-property-2a/reproduce.py`, with details in
`evidence/product-iteration-779.json`. No runtime behavior or inventory data
was established.

For levels with SEF `scr_inv` entries, such as `l6_2`, `--play l6_2` adds a
“Show SEF inventory preview (PORT_ONLY)” button. It renders `trade.scr` object
rectangles and one resource-art state per object, then lists the first SEF-
linked `.inv` rows as raw IDs and numeric tuples. This resource join does not
establish that the person is a merchant or that rows are owned/current stock.
Numeric-field meanings, ownership, selection, price/quantity, and buy/sell
transaction behavior remain UNKNOWN; static art state/compositing is PORT_ONLY.

### Person-bound trade-request preview in the placed terminal (Iteration1821)

The ordinary line terminal does **not** use the viewer's first-SEF-resource
shortcut. When an offered authored reply actually carries the recorded
`RS_PassToTradePanel` request, the close binds a preview to **that page's own**
placed person: the person id and the SEF row's own `inventory_reference` decide
the packaged `scripts\inventory\<reference>.inv` member, and every row is
labelled from the packaged `lit_names.sdb` / `descriptions.sdb` tables and the
`tech_names` reference map. Example (calculated PORT_ONLY): `l2_1`,
`L2_1.P55_Korchma_Trader1` «Торговец броней Межко» at (233,155), page `11654`,
reply `4293` → `inv009_armor_trader` → 417 rows, all named and described.

A trade request with no person-bound reference, or a reference whose `.inv`
member is not packaged, refuses the whole transition instead of publishing an
unrelated resource; the preview is cleared on `open`, `dismiss`, `restart` and
a `closed_without_page` close, so it cannot migrate to another speaker or level.
Rows keep their raw numeric tuples: this is an inventory **resource**, never
merchant identity, owned/current stock, price or quantity, and no purchase,
sale or transaction is modelled. The acquisition census and the offered-reply
join are `runs/iteration1821-c177-trade-request/{candidates.json,offers-v2.json}`.

The preview is **bounded**: the close prints one page of at most 20 rows with
an explicit range and total (`rows: 417 in 21 pages of 20; page 1/21 shows rows
1..20`) and a discoverable `trade-page <n>` command; the last page is partial
(page 21, rows 401..417). Page numbers and row ordinals stay **global** across
pages, so `trade-row 417` still selects the last source row while page 1 is
displayed. The complete page — header, summary, every row and the hint — is
**prepared before anything is written**, so a formatting or readout failure
leaves no partial page. `trade-page` is stateless and read-only and refuses a
missing preview, a non-integer, an out-of-range page and a preparation failure,
leaving the preview untouched; the older `page` spelling is not retained.

The preview labels every row with its **1-based source-order ordinal** in
brackets (`[1]` … `[417]`), and `trade-row <n>` prints exactly one row of the
**current** preview: the bound person, the SEF resource member, the ordinal,
and the row's id, reference, packaged name, packaged description and raw tuple
with its packaged provenance. The ordinal is the selector because the technical
id is not unique — 15 rows in `inv009_armor_trader` share `MON_1_0_1`. The
command is stateless and read-only: it selects nothing, publishes nothing, and
is refused when no preview is current or when `n` is not a 1-based integer in
range, leaving the preview and the session state untouched. Example:
`trade-row 1` → `MON_1_0_1`, reference 812, «Деньги», raw `1,10,100,500,1000`;
`trade-row 417` → `MAT_1_15_1`, reference 436, «Куски таулина».

`trade-find <technical-key>` is the stateless discovery form of the same
current preview: it compares the argument as the **exact case-sensitive**
packaged technical id and prints every match in source order with its original
**global 1-based ordinal**, reference, packaged name and raw tuple. Duplicate
ids stay separate rows — `trade-find MON_1_0_1` returns all 15 money rows, and
each returned ordinal remains usable with `trade-row <n>`. A valid exact key
with no match prints an explicit `matches: 0` body, distinct from the refusal
when no preview is current; missing or extra arguments refuse. There is no
prefix, casefold or fuzzy matching, no deduplication, no implicit selection and
no state change. The complete response is prepared before anything is written.

### Companion checkpoint schema 8 carries the stored ally orders (Iteration1855)

The l2_2_1 companion profile now persists the **stored ally order** of every
member, including a member who is no longer in the live roster. Schema 8 adds
one bounded `orders` block: an ordered list of rows that carry **exactly**
`person`, `policy_code` and `state_flag`, each person at most once, each value
an unsigned 32-bit integer. Nothing else is stored, so the file cannot carry an
unbounded actor blob.

`save` writes the rows from the live stored map and no longer refuses an
order-bearing companion checkpoint; the owner and journey profiles still refuse
with `the checkpoint schema does not represent stored ally orders`, because
those schemas cannot represent them. `resume` installs the file's rows, so a
fresh process shows the orders the checkpoint held — including the noncurrent
retained order — and `restart` still clears the live map while leaving the file
untouched. A row naming a person who is not an admitted member is refused on
load, and so is a malformed row.

The write side applies the same checks the reader applies, **before any byte is
written**: an unsupported party result, a removed roster carrying the reunion
result (or an admitted roster carrying the removal result), a roster that is
neither the admitted roster nor empty, and an order naming a non-member all
refuse with the previous file untouched. A flag-only row (a stored flag with no
policy code) is encodable: its `policy_code` stays `null` rather than being
coerced, so a resumed flag-only session can save again.

A successful companion Load **retires** the live `policy_result`: the file's
maps are the whole represented order state, so a decision computed against the
replaced map is no longer shown. The retained-flag order is reachable from the
authored pages — order `code0/flag1` first, then re-enter and choose the
`code1` reply — and stores `code 1` with the earlier flag still `1`.

### Schema 6 carries stored orders across the packaged travel (Iteration1862)

`save` now has one second representation for stored ally orders: an
**ordered journey**. It applies exactly when the live session has travelled
(the packaged `L2_1_e_L2_2_1` edge from `l2_2_1` to `L2_1`), still holds the
authored stored orders, stands at one exact packaged destination speaker
(`L2_1.P55_Korchma_Trader1` in the measured route) and has **no** calculated
Hero owner and **no** admitted destination roster. That population is written
as schema 6, profile
`calculated-placed-hero-ordered-journey-closed-progress-v2`, with
`owner: null` — owner absence is a recorded value, never a missing key and
never an empty owner — plus the same bounded `orders` block as schema 8.

Order authority comes from the **l2_2_1 companion admission source**, so the
destination's unknown membership is never used as an empty list and an order
naming a non-member refuses on both the write and the read side. `resume`
installs the journey identity (level, target, entry point), the orders, the
recorded owner absence and the recorded unknown roster, and it retires the
live `policy_result`. `restart` discards the loaded journey and orders while
keeping the checkpoint path and the file bytes.

Everything outside that bounded population keeps its old behaviour: a journey
with an earned owner saves as schema 5 with no orders, the companion profile
saves schema 8, and an order-bearing save anywhere else still refuses with
`the checkpoint schema does not represent stored ally orders`. Iteration1868
adds the destination-point restriction described under schema 7: an
order-bearing save that stands at neither measured point now refuses instead of
selecting a form by roster shape.

### Schema 7 records the RETURNED order-bearing journey (Iteration1865)

The packaged return edge `L2_2_1_e_L2_1` keeps the stored orders too, and there
the roster is **known**: `travel_to('L2_2_1')` from `l2_1` succeeds and
re-admits the companion roster. Schema 7, profile
`calculated-placed-hero-ordered-return-closed-progress-v3`, records that state
with `owner: null`, the bounded `orders` block and an explicit `party` list.

The `party` list is not free-form: `save` and `resume` both require it to equal
the **admitted** roster, and every order must name an admitted member. `resume`
installs the return entry, the roster, the orders and owner absence, and retires
the live `policy_result`.

Order-bearing profile selection distinguishes **three** populations instead of
testing a collection for truthiness (Iteration1868): unknown (`party is None`),
known empty (`HeroParty(())`) and a known admitted roster are classified by one
shared predicate, `placed_checkpoint.ordered_population`, used by the writer and
both ordered readers. Each ordered form is bound to its own measured point, and
each refuses a population it cannot represent **before any byte is written**:

| Point (`RL_5`) | Representable | Refusals |
|---|---|---|
| journey `l2_1` at `(233, 155)` | unknown only, closed empty committed block | a known roster (empty or not), a non-empty committed block |
| returned `l2_2_1` at `(110, 63)` | known, non-empty and equal to the admission, closed empty committed block | unknown, known-empty, any other roster, a non-empty committed block |
| anywhere else | nothing | `the ordered checkpoint supports only …` |

Both points are enforced on the **read** side as well as on the write side
(Iteration1870): `_require_ordered_point` refuses an ordered document whose
identity is not that form's own point, so a valid-source document relabelled to
the other profile is rejected before any state moves. The committed block is the
measured closed *empty* population — the ordered encoding has neither a
`party_result` field nor a committed population, and `resume` installs
`party_result = None` by design rather than by omission.

The returned reader applies the same rule: `decode_ordered_return_checkpoint`
refuses an empty admission, so a `party: []` document can never be installed as
a legitimate returned journey. The journey reader's `admitted_members` argument
is the **order authority**, not a destination roster — the journey form records
unknown membership and installs `party=None` by design, so it deliberately does
not refuse on a non-empty authority.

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
and the exact ASCII area key parsed from the top-level `BT_INFO` chunk.
Server.dll's save reader passes that key to the per-level loader, which looks
up the matching named `BT_PNAME` record and consumes its `BT_RGINF` and
`BT_ENTS` chunks before resolving a `.sef` level path. The `.lvl` resource
preview below is a separate PORT_ONLY visualization, not native save loading
or a full saved-scene reconstruction.
If a numeric save is unreadable or the configured `Saves` directory is missing,
the viewer shows the error without opening a partial browser. After fixing the
input, the ordinary browse button can be used again.

When a matching packaged `.lvl` resource exists, “Preview packaged scene
(PORT_ONLY)” renders that resource scene only. It does not reconstruct saved
position, changed actors, inventory, or world state.

In the non-`rl_5` viewer, the selected save's `BT_INFO` area can also be
loaded into the active generic debug mover only when that exact key appears
among the slot's `BT_PNAME` records and the exact lowercase
`levels\\lvl\\<key>.lvl` resource exists. This route requires user-entered
source-pixel `x,y` coordinates; it never chooses a captured/default actor
position. The start is checked by the viewer's image-derived void mask, not
native walkability. The result is labelled `PORT_ONLY`: it creates only the
generic debug `Player`, not native actor identity, saved position, `BT_ENTS`,
inventory, quest state, or a resumed save. Slots without an exact `.lvl`
resource (including the observed `L106` slot key) remain preview-only; no
alias is inferred.

“Load wallet into inventory (BT_HERO only)” loads the selected save's root
actor `+0x10` owned-item group into local viewer state and displays its calculated
money total. `save_reader.load_hero_wallet` follows the native root serializer's
three inline inventory references, bounded item records and extra-record spans.
It sums only kind `0x12` amounts with signed 32-bit wrapping, rather than using
a default balance or treating saved pointers/IDs as live identity.

The save-browser wallet load also reads `load_hero_root_state`'s signed
`BT_HERO` dword at stream offset `0x128` (three initial dwords plus `0x11c`
bytes). Native type-2 root restoration writes this field to actor `+0x14fc`
(current LIFE), so the inventory caption displays the saved root value.
This does not identify the root as the visible player or as per-level key3;
it does not restore the per-level actors or apply combat effects.

The calculated saved-owner view now resolves each stored reference through
the complete technical-name/provider table and the matching numeric `.itm`
template. The native Server allocator stores its resolver output at current
item `+0xa8`; corpus-wide IDs and embedded template headers match. The viewer
shows raw saved kind/reference/amount and packaged icon art where present,
without native item names, row/slot placement, tooltip parity, or restoration.

Iteration864 independently joined native selected actor 22 → owner 43 → owned
items 82/83: kind `0x12` amount 1000 and kind `0x19` amount 1. The native
inventory screenshot shows 1000 and the money tooltip; slot0's second BT_HERO
group supplies those same kind/amount pairs. These IDs are observed runtime
values, not port constants. Evidence: `evidence/product-iteration-864.json`.
The native writer selects its root through the same script player accessor.
The root object's serialized current LIFE is the one additional field decoded;
other BT_HERO fields and actors remain opaque. This is a read-only save-state
slice, not native save loading or a complete saved-world restore. It does not
implement combat, equipment, spending, loot, trade or quest execution. Source
saves are never modified.

## Explicit resource-level scene switches — PORT_ONLY

The L1_3 viewer exposes one explicit button for the parsed
`tg_exit_L1_2.scr` `WD_LoadArea("L1_2", "L1_2_e_L1_3")` edge. In the
slot3/L3_1 saved-area viewer, it exposes a second exact route:
`tg_exit_L3_2.scr` to the packaged L3_2 scene, with named entry record
`L3_2_e_L3_1` at Server cell `(24,154)`, direction enum `7`.

Both buttons are explicit resource-level PORT_ONLY scene switches. They do
not require mover proximity, hit-test or execute a native exit trigger/map
dispatch, apply entry cells to viewer pixels, create/reposition a player, or
carry actor/save state. The L3_1 archive also names three exit targets whose
exact `.lvl` members are absent; they are not aliased or presented as usable
routes. Native trigger activation, occupancy adjustment, landing transform,
actor identity and persistence remain unresolved. The supported behavior is
loading the exact renderable destination scene and displaying its entry-record
metadata without an actor.

## Calculated fresh-Hero current owner — bounded native-backed subset

Iteration922 adds `inventory.initialize_fresh_hero_inventory`, used automatically
by the L1_3/Kotar viewer session. It reads `hero_items.inv`, decodes the XOR-AA
technical-name provider and loads the referenced tag-4 item template. It takes
explicit world-scalar/RNG-seed inputs, not a save or captured owner/quantity.

The recovered five columns are minimum/maximum level, chance percent, and
minimum/maximum quantity. The gate uses Server world+0x26c4 plus one and applies
`level_offset` to both inclusive bounds. Fresh empty-owner first fill cannot be
suppressed by the regeneration result, but still consumes that native RNG draw.
The recovered Server CRT RNG advances `seed = seed*0x343fd + 0x269ec3` modulo
32 bits and returns `(seed>>16)&0x7fff`. Its probability comparison uses the
observed x87 control word0x007f: 24-bit precision, round-to-nearest. Draw32767
rounds the product to exactly1, so even chance100 can fail the strict `<`
comparison. The earlier unrounded certainty assumption was disproved by the
owned-thread context capture and is not implemented. Degenerate quantity ranges
return the lower bound without another draw; money quantity is split at its cap.

The resulting current-owner model provides kind-filtered money and exact-reference
counts with signed-dword accumulation. Two independent no-input native samples
at world scalar1 match the calculated kind18/reference812/amount1000/cap100000000.
The viewer explicitly selects world reset0 and seed1 as PORT_ONLY bootstrap
inputs; native startup seed/history, call ordering and visible-player identity
are not restored. Its calculated RNG state after first fill is retained for
future continuation, not claimed identical to the native thread. Output agreement
with native samples is not proof of matching RNG input/causality. The model is
discarded on manual destination or saved-area scene switches. Saved BT_HERO
previews remain separate and do not replace this current owner.

Iteration958 closes the source-side name/current-owner edge without introducing
a native actor key. The fresh `FUN_14018990` branch writes the literal `Hero`
name and stores the `hero_items.inv` loader result at that same actor's `+0x10`.
The static `RS_PersonAddItem` path resolves the exact script name, then follows
the resolved actor's `+0x10` through the owner map (`evidence/product-iteration-769.json`).
The port now carries `ScriptPersonOwnerBinding("Hero", CurrentInventory)` from
the fresh calculated initializer through the admitted Kotar item consumer and
retained repeat. Missing bindings, identity-free owners, and other person names
fail before the immutable owner projection changes. This is a portable
source-backed association only: resolver eligibility, native actor/client
admission, visible sprite identity, and runtime item-call causality remain
unproved. Evidence: `evidence/product-iteration-958.json`.

This closes calculated baseline initialization, not a playable inventory UI.
Non-degenerate random quantities, multi-row first fill, regeneration, equipment,
spending, native startup RNG provenance and persistence remain unsupported.
Slot art is a PORT_ONLY preview, not an owned-item layout. Evidence:
`evidence/product-iteration-922.json`.

## Calculated Kotar farewell grant and pending quest handoff

Iteration923 connects the selectable `0x3583` reply to the compiled CScript
branch instead of its captured-clear shortcut. It calculates
`L1_Svetlograd_s1_MainQuest=1`, dispatches
`RS_PersonAddItem(Hero,QST_1_0_51,1)` through that explicit current-owner
binding, retains
`RS_StorylineQuestEnable(road)` and `RS_StageEnable(road,road_1)` in order,
and calculates the `D_CloseDialog(0)` request.

The technical provider and tag-4 template supply the item identity and raw fields;
native process-local owner/registry IDs are never port constants. Supported
kind25/flags0x28/cap1 items receive a distinct record: existing cap-one records
are not merged, and kind25 bypasses the mode-zero duplicate rejection. The selected
grant consumes no calculated RNG draw. The actual farewell button changes the
current owner from money1000 alone to money1000 plus reference1019/amount1.
This matches retained native output from Iterations885/889, not an observed
instruction-level causal trace.

The session commits validated effects together; native failure/rollback policy
was not claimed. Iteration923 retained quest requests; Iteration925 consumes the
supported registration projection described below, without completion semantics.
Iteration931 replaces local hiding with calculated close delivery through the
Client presentation cache. The active generation advances modulo2^32, the
modeled conversation is released, and the three-word `(generation,0,0)` prefix
clears both cache mirrors and visible dialogue. Iteration934 calculates initial
generation1 from the admitted native reset0; normal pages and close advance
calculated state. Actor/client admission, full payload and scheduling remain
unknown. Retained-repeat user input was unsupported before Iteration952.
Iteration952 adds one calculated retained-state repeat affordance after the initial
supported quest requests drain. It reuses the session inventory, quest and diary
registrations; resets only dialogue LastPhrase/LastAnswer and starts a fresh
DialogueDelivery generation. The resource-derived repeat page is SDB-exact to
Iteration951's visible native page; its own reply calculates only
`Kotar_povtor=2` and close. Native repeat input/effects remain unobserved; the
repeat page sound is PORT_ONLY. The initial farewell reply is an explicit
calculated-only UI choice, not a newly discovered native selectable key.
Native item actions, modifiers, quest completion, save/load persistence, further
repeats and equipment-route semantics remain unsupported. Seed1/reset0 and
visible-player identity retain the Iteration922 limits. Verification drives the
actual Tk viewer through initial farewell, retained repeat and close, and compares
exact inventory records, pending quest records and dated diary/quest roots across
the repeat.
Evidence: `evidence/product-iteration-952.json`; artifacts under
`runs/iteration952-retained-repeat/`.

## Iteration952 retained-state Kotar repeat

The first farewell is calculated from the exact packaged route; its selectable
UI reply is labelled PORT_ONLY because the native answer was not selected in the
admission run. Its close retains the calculated item1019 grant and queues the
known `road`/`road_1` registrations, which drain before the repeat affordance is
enabled. The repeat re-entry is a distinct same-session UI operation: it does not
rerun fresh-Hero inventory initialization or quest setup. It resets only
`LastPhrase`/`LastAnswer` to zero and admits a fresh delivery generation.

The complete packaged repeat branch resolves keys `0x3203/0x321A` to the exact
SDB strings visible in the Iteration951 native screenshot. No script state,
inventory or deferred-command effects occur on entry. Reply `0x321A` calculates
only `Kotar_povtor=2` followed by dialogue close; there is no item, queue or
reward result, and no native reply/side-effect parity observation. The actual
Tk viewer presents this explicitly as a calculated repeat; open/close screenshots
record exact equal inventory records, quest roots and pending records, and dated
diary roots. The repeat audio command remains PORT_ONLY. A further repeat is not
implemented. Tests cover the exact resource path, rejected wrong state and
generation reset after close; native dialogue remained visible and unclicked.
Evidence: `evidence/product-iteration-952.json`; complete runtime-UI state and
screenshots: `runs/iteration952-retained-repeat/ui/`.

## Calculated quest registration and partial storyline journal

The actual `0x3583` farewell now queues the graph's `RS_StorylineQuestEnable`
and `RS_StageEnable` requests into `quest_registration.QuestRegistrations`.
References resolve through packaged `single_quest_tech.sdb`; there are no
captured quest keys, records or journal rows as calculated inputs.

A count query leaves requests untouched. The next port UI event turn consumes
the supported root/child admission projection. For the packaged Kotar path,
root482 gains child483 and pending count changes2→0, matching the independent
Iteration924 native before/query/fill/post-state observation. The native host
descriptor's sentinel, boolean flag and byte-selector rules are calculated;
Iteration925 closes command0x16's decoder-to-Client diary callback link.

“Open storyline journal (calculated registrations)” initially shows an empty
fresh-session registry. After the farewell it displays the resource-resolved
enqueue-time date, title and registered child description. Opening the window
does not create or consume quests; an already-open window updates on admission.
The existing item grant and local MainQuest write remain intact.

Iteration926 calculates the native zero-variant startup clock from the actual
initializer's `[1124,5,11,0,6,12,0,0]` inputs, not the screenshot date. The alternate
initializer branch is `[1126,12,10,0,8,0,0,0]`. Default-rate elapsed ticks advance
at60× using recovered calendar arithmetic; month/day snapshots are one-based.
Requests retain their enqueue-time date across count/fill and diary rendering,
with the native host's u16/u8/u8 narrowing and Client's unsigned D.M.Y format.
Native-code emulation independently checks startup, wrap, carries, leap/year
boundaries and large deltas; retained native924 records/874 screenshot provide
the independent gameplay-date oracle. No captured clock words are inputs.

The native zero-duration-year ordinal guard ignores whole decomposed days/months;
the port preserves this behavior rather than substituting normal elapsed-date
addition. The UI polls monotonic milliseconds every50ms: frame/pause scheduling
is PORT_ONLY, not native dialogue or uninstrumented timing parity. In the fitted
ordinary L1_3 viewer, **Hold calculated clock (PORT_ONLY)** and **Resume
calculated clock (PORT_ONLY)** control only this same session GameClock. The
visible status displays all eight calendar words and running/held state. Hold
accounts elapsed time through the click before stopping; resume rebases that
clock, so held elapsed is excluded. The 50ms timer and Tk event loop continue;
this is not a whole-game pause. The Kotar checkpoint remains disabled while
held, and resource-scene handoff invalidates the clock control. Native pause
dispatch and timing parity remain unsupported. Iteration927 also projects the
second date group for an admitted-root `RS_QuestComplete` command:
start date is retained, completion date is captured at enqueue, and the
receiving diary uses completion date for the nonzero partition.

Fitted ordinary L1_3 rendering reads the current Kotar page from the existing
live presentation state and draws the NPC utterance after the final image fit,
using the normal 18-pixel UI font in display pixels. Its panel width is bounded
by the frame and 720 pixels; height follows wrapped text. When content exceeds
the standard 8-pixel exterior vertical gutters, fitted mode reclaims those
gutters without changing font, line spacing, or horizontal wrapping. It still
fails closed if content exceeds the entire frame. The same page's reply labels
remain in adjacent Tk choice controls. This changes legibility only: source
text, page ownership, admission, choice delivery, and game-state semantics
remain unchanged. It neither enlarges nor crops the fitted scene and
does not claim native font/panel parity. The final pinned C055 real-Tk consumer
run at 990×743 and 495×371 integrated the fitted-display edge probe into the
original acceptance route. At both scales, disconnecting only the fitted phrase
publication callable left page identity, active delivery, and gameplay
unchanged, removed all 1071 matching phrase glyph pixels from actual display,
and exact callable restoration recovered all 1071. The same matrix exercised
initial/later branching/farewell and retained-repeat pages, two dismissal/
re-entry cycles, clear-edge ablation, required-source refusal/restoration/retry,
and scene invalidation/stale-callback refusal; guarded input and clean teardown
passed. Manifest and actual display captures are in
`runs/iteration1219-c055-display-edge/attempt2/`; pre/post pin receipts each
cover 13 source entries, 16 archives, and two members; the manifest separately
lists 10 source hashes. Attempt1's harness import failure remains separately
retained. The independent r2 review accepted this fitted-edge causal proof but
found display-only pan/inverse-pan and controlled same-page reflow/refresh/
restoration invariants untested. That historical r2 gap motivated the final
Iteration1220 matrix; its attempt1 was a harness failure caused by requiring
running `GameClock` object identity, not a pan result. Corrected attempt2
passed the pinned pan/inverse-pan and same-page reflow/restoration checks at
both scales. The independent r3 recovery review closed C055 COMPLETED with
`acceptance_met:true` and `project_complete:false`; see
`reviews/review-RE-C055-r3-recovery.md`. This proves bounded PORT_ONLY fitted
presentation, not native font/panel parity or whole-project completion.
Non-fitted callers retain source-space composition.
Iteration1409 fixes the initial C088 Kotar overflow by reclaiming exterior
vertical gutters while preserving font, line height, horizontal wrapping and
scene size. Its source-backed phrase rendered at both ordinary Tk scales.
Attempt2 recorded route3551→3AAD→3583, one item1019, dated Journal482/child483,
retained repeat321A, movement, a same-process fault/retry and clean Quit.

The verified C088 r1 review found a prior reply row0x31AD beneath current
0x3583 in both farewell captures, while the sampled page/selectability record
contained only0x3583. That mismatch established neither a live stale button nor
a product defect.
Iteration1410's ordinary Tk observer now joins the full live widget inventory
and page/callback epochs to two unmodified full-root screenshots at each settled
initial/stage2/farewell/repeat page, at fitted scales1/2. Consecutive captures
150ms apart have identical page/widget signatures and expanded dialogue-region
pixels. The current choices are exactly initial0x3551, stage2 0x3AAD and0x31AD,
farewell0x3583 only, and retained repeat0x321A; 0x31AD is absent from both the
settled farewell screenshot and its complete live button inventory, but remains
a valid stage2 choice.
The same original route passed at both scales: one item1019, dated Journal482/
child483, repeat without duplicate effects, ordinary Right movement, and clean
Quit. Scale1's same-page publication fault retained the prior presentation,
restored the exact callable, and retried the same action successfully. The
discrepancy was not reproduced after settling, so no product-source change was
made. Evidence: `runs/iteration1410-c088-settled-observer/attempt2/manifest.json`;
attempt1 is retained as a run-local observer NameError before choice capture.
Bounded PORT_ONLY; no native font/panel parity or arbitrary-page fit claim.

This is **bounded command/state projection, not complete quest execution**.
Actual Ivlis/world/script invocation, full wire records and persistence remain
unsupported. A new completion button or manually placed actor was not added.
Existing-root storyline re-enable export and child-without-root input fail
explicitly. Layout and event-turn scheduling are PORT_ONLY. Resource-only
scene switches disable this session rather than imply saved/travel restoration.

Evidence: `evidence/product-iteration-925.json`; native differential, rejecting
registration ablation and actual Tk before/after surfaces are under
`runs/iteration925-quest-integration/`.
Iteration926 evidence: `evidence/product-iteration-926.json`; the reproducible
native-code oracle, calendar differential/ablation and actual live/next-day
journal surfaces are under `runs/iteration926-integration/`. The controlled
next-day GUI run changes elapsed input only, never quest/date state.

## Admitted-root completion projection (Iterations927–928)

The existing deferred-command pipeline accepts `RS_QuestComplete(reference)`
for a registered root, including earlier pending stage enables. A pending
root request remains unsupported. Native
`140591B8` is the completion writer, not a pure lookup: it resolves the SDB
reference, retains root start data and visibility, supplies current end data,
and queues child/root updates. `14004F14` is the lookup it calls.

Root completion changes the raw status to1; drain calculates selector
`511 - nonzero-root-count`, projected to one byte at the Client boundary.
Zero-status admitted children supply completion records. The writer's second
pass copies the same-root pending snapshot with status1, including preceding
stage enables and the just-generated child records; the root header follows.
An enable for a previously absent stage is therefore admitted by fill and then
closed by its completion copy. Re-enabling an already closed stage before
completion also ends closed. The original enable is not changed in place.
Repeated root completion refreshes end date without changing start date.
Missing-root and pending-root completion fail explicitly in this bounded model;
missing-root native emulation reached an unmodeled path, not a proven noop.
Opaque stage template flags/selectors/date bytes are not full-wire modeled.
The unused child selector0 is an explicit PORT_ONLY neutral projection, not an
initialized native-field claim.

Eight exact packaged `RS_QuestComplete(road)` calls are in
`scripts\dialogs\zlato_czen_1\l2_2.p71_ivlis.d71.age.cs`.
Iteration928 resolves the exact `scr_dialog` key from
`levels\single\l23\l23.sef`: declared person `L2_2.P71_Ivlis`, display name
`Бессмертный Ивлис`, raw position `(127,186)`. This is scene/resource ownership,
not live actor identity or pixel geometry. All eight completion calls directly
follow `RS_StageEnable(road,road_5)`, preceded by
`RS_SetLocationAccess(L21_1,2)`. At928, node253's two-argument location command
was unsupported; this did not prove invalid native dialogue input. Iteration929
closes its existing-numeric-variable mutation and getter contract below.
Global-map effects, Tag2 at1338 and actual click-time entry/state handoff
remain unsupported. No configured save has current areaL23.
Thus the command-to-diary subset is executable, **not a new playable completion
route**. No manual completion control or recorded-state injection was added.

`runs/iteration927-completion/verify_completion.py` compares actual native
writer/drain bytes with the integrated model under synthetic ABI fixtures and
resource-backed references. Its real-node argument extraction is explicitly
not graph execution. The GUI smoke uses a controlled command input to observe
the actual renderer; it is not natural gameplay or a new production control.
Iteration928's `runs/iteration928-ivlis-invocation/verify_batch.py` additionally
compares the real decoded stage-enable/completion pair against four native
writer/drain cases, including new-stage admission, and a rejecting status-copy
ablation. Stage opaque extras are explicitly outside that differential.
Evidence: `evidence/product-iteration-927.json` and
`evidence/product-iteration-928.json`.

## Existing numeric location-state effect (Iteration929)

The strict CScript evaluator executes `RS_SetLocationAccess(reference, value)`
only when a known-existing numeric `<reference>_state` input was supplied.
It converts the supported signed32 argument word to an unsigned-valued double
and records the write in the existing calculated script-state pipeline.
Following supported predicates see that value; caller input remains unchanged.
Missing or nonnumeric port state fails explicitly: missing world modeling
is not evidence of a missing native variable. No fresh default is synthesized.

Native provider `DAT_1407F9A0` is constructed by `14002510` with vptr
`1408C410`. Its `+0x14` method `14002118` returns record kind (not an array
index), or `-1` when absent. The `+0x1C` setter `140021CC` finds the same
record and replaces only its double at `+0`, preserving kind at `+8` and
opaque auxiliary word at `+0xC`. Kind3 is protected. The `+0x10` numeric
getter `140020A8` reads the new double into its output buffer. Native absent,
kind3 and permission-false paths do not change the record; these are verified
ABI cases, not fallback behavior for incomplete port state.

`runs/iteration929-location-effect/native_effect.py` executes the real handler,
type lookup, setter and numeric getter with controlled permission/hash-lookup
boundaries. Eighteen native cases include unsigned edges and guard paths.
The evaluator differential compares fifteen numeric cases and rejects a
deliberately suppressed write through a following dialogue branch.
This verifies an executable interpreter subset, **not restored L23 gameplay**.

The full original Ivlis graph with diagnostic13009/15196 and an explicitly
supplied numeric location state now passes node253 and stops at node267's
unsupported `0x04000005`. Those inputs remain hypotheses; no actual entry,
fresh variable population, type3 world model, map selection/travel or save
persistence is established. The static global-map preview is intentionally
unchanged. Evidence: `evidence/product-iteration-929.json`.


## Calculated active dialogue close delivery (Iteration931)

`dialogue_delivery.DialogueDelivery` models the admitted active close
continuation used by the calculated Kotar farewell. The viewer now delivers its
computed header to `DialoguePresentation.receive`; drawing and dialogue guards
use the resulting closed presentation, not a separate local-hide flag. Inventory,
script state and dated quest/diary state survive the transition.

Iteration1280 extracted `replay.kotar_session.prepare_calculated_kotar_close`
and `drain_calculated_quest_registrations` as a shared non-UI progression
boundary. The first validates the supported calculated terminal result and
prepares delivery close, clock update, deferred registrations, owner and script
state before the Tk caller commits presentation clearing. The second consumes
the counted registration batch into the same session diary. `input_play.py`
uses both, so another consumer can reuse these transitions rather than duplicate
them. The terminal consumer runs from the repository root as:

```text
python -m replay.kotar_terminal
```

It reads the configured `levels.pak`, `scripts.pak`, `sdb.pak`, and `items.pak`
and offers current calculated selectable row numbers plus `inspect`,
`inspect <owned-reference>`, `journal`, `repeat`, `save`, `help`, and `quit`.
`inspect` without an argument retains the owner/Journal summary.
`inspect <owned-reference>` checks the current owner's actual records at command
time. `inspect 812` shows the guarded currency name and raw kind/reference/amount
without borrowing item1019 detail. Owned `inspect 1019` adds its guarded name,
packaged description, and `Вес: 0.1 кг`. Invalid,
ambiguous, unsupported, and unowned requests are refused without synthetic
records. A supported owner row remains visible when an optional resource read
fails; that field reports the source/resolver failure. The overview `inspect`
names every live owned row beside its raw kind/reference/amount through the
same shared resolver (`Деньги` for money, `Браслет Алдана` for the earned
bracelet, each with its evidence qualification); rows whose names are
unavailable stay visible with an explicit unavailable marker and never lose
their raw identity. Names track the live rows across the earn and the
retained repeat, and a fresh checkpoint reader renders them from its
restored rows. Inspection does not
advance the clock or mutate owner, script, quest, Journal, phase, admission, or
delivery state. The name join remains STRONG_INFERENCE with native lookup
unproven. It uses the same close/drain transition; `repeat` is available once after
initial close. `save` is explicit and only writes at a supported settled
boundary; EOF and quit never autosave. It does not import Tk or launch the
native game.

The Kotar owner summary also shows calculated carried weight: packaged item
weight in native 0.1kg units multiplied by each owned row amount. A missing or
corrupt weight source reports an explicit unknown total rather than a partial
number; the maximum remains unsupported. This PORT_ONLY readout does not claim
native capacity or encumbrance behavior.

The owned-item consumer route, detail-resolution retry, guarded required-source
refusal/restoration, state comparisons, and finite input pins are recorded in
`runs/iteration1287-c066-owned-item-inspection/attempt3/acceptance.json` and
`evidence/product-iteration-1287.json`.

Iteration1288 keeps Kotar's packaged generated lines in `source_lines` and
passes their presentation through the shared strict `dialogue_text` formatter.
The `HeroName` input is the captured L1_3 name `Вертас` admitted by the validated
Kotar stage-two anchor in `evidence/scenarios/kotar-stage2-selection.json`;
captured phrase bodies are not used as dialogue. The source-owner key `Hero` is
separate, and the RL_5 capture `Cergx` is not a Kotar fallback. Unsupported
tokens or missing anchor-scoped names fail before the new page is published.
This is captured/PORT_ONLY text presentation, not a recovered native identity
lookup or broader name service. Actual standard, fresh-resume/retained-repeat,
and separate generated `0x3AAD` process results are in
`runs/iteration1288-c067-captured-name/attempt4/standard-acceptance.json` and
`runs/iteration1288-c067-captured-name/attempt3/early-acceptance.json`; the
`runs/iteration1288-c067-captured-name/attempt5/recovery-acceptance.json`
records the independent formatter-call failure (unchanged active state/delivery,
exact callable restoration and same-choice retry) plus a guarded missing-name
input refusal. The captured-input file was restored byte-for-byte at the same
path; a fresh standard consumer retry then passed. Product, observer, config,
capture, configured-PAK and checkpoint-reference pins matched before/after. No
Tk or native game/DXWnd process was used.

Iteration1289 adds `python -m replay.zemfira_terminal` as a foreground-free
stdin/stdout consumer for the bounded configured RL_5 Zemfira D143 route. It
admits the packaged `L2_1.P143_Zemfira` binding and configured RL_5 roster,
retains raw generated lines while expanding token-bearing text with the scoped
admitted `Cergx` capture, and publishes only calculated choice `0x19F5` then
`0x384`. The second page displays `0x3AF0` but offers no choice. The supported
`0x384` result writes session-only `L23_zevfira_povtor=4`, removes Zemfira, and
closes the PORT_ONLY delivery; repeat entry applies `HeroHasParty=2` and adds
one roster member. Explicit PORT_ONLY dismissal, quit, and EOF never persist or
claim native close/audio/actor parity. Validation and recovery records are in
`runs/iteration1289-c068-zemfira-terminal/acceptance.json` and
`evidence/product-iteration-1289.json`.

Iteration1290 extends the same configured terminal through the authored
`4391 → 4394 → 4443 → 9741/568` route. The three policy-branch replies,
`4391`, `4443`, and `568`, are offered only at their respective source pages.
`892`, `4462`, and `4502` remain visible-but-unoffered (and `15088` stayed
unoffered until Iteration1441 offered it on page `15090`); the existing
C068 `6645 → 899/900` removal path is unchanged.
The shared policy producer stores `CMD_ALLY_ALL_TARGET` (code 1) for the
admitted named companion, and `inspect` reads the stored policy afresh:
`POLICY_SET`, `decision_supported=false`. Reply `568` closes the calculated
dialogue; the same session re-enters at `886` without resetting the policy.

The actual mixed stdin/stdout route then exercises C068's `6645 → 899 → 900`
remove/close and `15090` add-back. The stored order remains readable while the
companion is absent and after the repeated PORT_ONLY dismissal/re-entry, with
one roster member. `inspect` retains raw source lines separately from presented
lines. These are calculated PORT_ONLY transitions, not native reply, identity,
close, actor-lifecycle, combat-decision, or save-persistence parity.
Acceptance and recovery artifacts: `runs/iteration1290-c069-terminal-policy/`
and `evidence/product-iteration-1290.json`.

Iteration1441 offers the authored reunion reply `15088` on page `15090`
(previously visible but unoffered). Selecting its current row applies the
exact calculated follow-on: source close with the single session write
`L23_zevfira_povtor=10.0` (the persisted repeat value), no party/policy
commands; the companion stays admitted with one roster member. The close
re-enters as `authored_return`, so continued settled movement and
current-camera talk keep working. Row selection, validation, effect
candidate, delivery/presentation publication and the one-shot effect-edge
failure/retry regression are covered in `tests/test_zemfira_terminal.py`
(34 tests).
Iteration1291 integrates the existing `GroundMovement(use_native_occupancy=True)`
into the same foreground-free `python -m replay.zemfira_terminal` consumer.
`walk X Y` accepts unscaled 1024x720 viewport pixels only while the calculated
dialogue is closed, calls the captured `command_screen`, and synchronously drains
real `advance` ticks. Read-only `inspect` exposes the selected HERO movement
projection (entity ID 1), route, intermediate/world position, cell, camera,
clock, and the fixed `movement759-distinct-detour-command` occupancy snapshot;
route diagnostics remain separate from gameplay state. A walk reports arrival
only after the mover settles at its requested cell.

One ordinary stdin/stdout process preserves that exact mover and stored policy
across the 568 source-close, 886 re-entry, 6645→899→900 removal, 15090 add-back,
PORT_ONLY dismissal, a second walk, and another re-entry. Active-dialogue walk
refusal is a terminal policy, not a native gameplay gate. These routes remain
PORT_ONLY calculations over captured terrain and fixed occupancy: dynamic NPC
movement, actor/proximity identity, native AI/formation behavior, and save
parity are unsupported. No Tk, audio, game process, or save writes are used.
Acceptance and guarded-input recovery: `runs/iteration1291-c070-ground-movement/`;
product evidence: `evidence/product-iteration-1291.json`.

### Zemfira terminal camera navigation (PORT_ONLY)

The existing foreground-free terminal accepts `pan <dx> <dy>` and explicit
`follow on|off` camera commands only while the calculated dialogue is closed.
Pan deltas are signed, unscaled viewport/world pixels. The command reuses
`GroundMovement.pan_camera`, which clamps to the admitted scene and disables
follow. `follow on` opts into the existing `set_camera_follow` policy using
`min(630, viewport height)` as its unobscured ground band; `follow off` leaves
the camera origin in place. Read-only `inspect` already reports the live camera
origin and follow state.

`walk` continues to accept the same unscaled viewport coordinates. Each
synchronous movement tick calls `advance` and then the existing
`update_camera_follow`, matching the RL_5 viewer's caller order. Thus a walk
after pan/follow converts its viewport target through the current camera origin,
and follow tracks actual intermediate and settled mover positions without
assigning the hero position or resetting route/clock state. Camera commands
refuse malformed or active-dialogue requests; the terminal reports unchanged
state only after comparing the complete supported session snapshot. This is a
PORT_ONLY terminal/view policy, not native camera or dialogue-gate behavior.
Iteration1292's actual configured stdin/stdout acceptance settled three walks
through the changing camera: `[57,69]` used current `[116,324]` instead of stale
`[176,342]`; `[59,70]` used current `[176,312]` instead of stale `[116,324]`;
and post-party `[59,72]` used `[166,319]` instead of stale `[176,319]`.
Follow tracked the second walk's real intermediate camera `[176,314]` and
settled camera `[176,319]`. The same session retained code-1 order and the
one-member roster through removal/add-back, explicit PORT_ONLY dismissal and
final 15090/15088 re-entry. All three walks exposed real intermediate and
settled states.

The same-process `pan_camera` pre-publication disconnect preserved the full
supported snapshot, restored the exact callable, and accepted the same command
on retry before completing the route. A separate configured loader refused a
truncated slot1 only in guarded run-local copies (exit 2); exact bytes were
restored at the same path and a fresh process completed the route. All 37
finite product/observer/configuration/input hashes matched across consumer runs.
Evidence: `runs/iteration1292-c071-camera-navigation/acceptance.json` and
`evidence/product-iteration-1292.json`. These remain calculated PORT_ONLY
results; entity ID 1 is the selected-HERO projection, not a Zemfira/native
actor identity claim.

`inspect` also emits the PORT_ONLY target marker JSON derived from the current
camera. `talk <viewport-x> <viewport-y>` accepts unscaled viewport coordinates
and enters only when they hit that current marker. The marker projects the
retained capture at world `[774,796]` through the live camera; its 12-pixel
hit region is a viewer convention, not recovered native geometry. It is not a
live actor pose, proximity check, or proof of current native actor identity.
After pan/follow changes the camera, inspect the new marker; a stale point can
miss. Malformed, out-of-viewport, unsettled, active-page, and missed requests
refuse without changing the complete supported snapshot. `talk` never falls
back to movement.

Iteration1298 exercised the complete current terminal route in a separate
actual `stdin`/`stdout` process. It selected reply keys
`[4391,4443,568,4391,4443,568,6645,900]` (decimal), and both walks emitted
intermediate and settled records. After the first walk settled at `[57,69]`,
`pan -20 0` changed the camera from `[176,294]` to `[156,294]` and the marker
from `[598,502]` to `[618,502]`; the old point refused with the full supported
snapshot unchanged, while the current point re-entered page
`[886,892,6645,4391]` with code-1 policy and one member. The route then selected
`6645` and `900`, observed the empty roster, and re-entered at
`[15090,15088]` with one member. After explicit PORT_ONLY dismissal, follow was
enabled, a second walk settled at `[59,72]` with camera `[176,336]`, and the
current marker `[598,460]` opened `[15090,15088]` again without a duplicate.
Fourteen `inspect` snapshots retained code-1 policy and no fabricated state
flag; the party-repeat path recorded its session-only overrides.

All of these are calculated PORT_ONLY transitions, not native reply, actor,
pose, proximity, camera, or save parity. The accepted process, exact streams,
source keys, camera/marker points, and checks are in
`runs/iteration1298-c073-order-target/attempt3/acceptance.json`; all earlier
probe and harness attempts remain in `probe-attempts.json`.

### Zemfira terminal checkpoints (PORT_ONLY)

The existing foreground-free Zemfira terminal reuses the RL_5 schema-2
`Rl5SessionCheckpoint` codec and atomic writer. The default explicit-save path
is `runs/port-checkpoints/zemfira-rl5-v1.json`; `--checkpoint-path PATH`
selects another project-local destination. Start a separate process with
`--resume-checkpoint PATH` to resume it. Without an explicit save, quit and EOF
never write a checkpoint. A rejected resume exits instead of starting a fresh
dialogue.

```text
python -B -m replay.zemfira_terminal --checkpoint-path runs/port-checkpoints/zemfira-rl5-v1.json
python -B -m replay.zemfira_terminal --resume-checkpoint runs/port-checkpoints/zemfira-rl5-v1.json
```

Save requires a closed dialogue and settled movement at the supported
one-member source-return boundary (acknowledged order pages close via `568`;
the authored order-menu cancel is `4502`) or post-add-back party-repeat
boundary. Code `0` is admitted only with its supported flag `1`; code `1`
retains either an absent flag or the flag `1` reached after code `0`. Other
order/flag combinations remain refused. Resume checks the configured save, PAKs,
admitted name capture, movement and terrain sources, and the exact occupancy
snapshot file/id. It restores the represented position/fraction/cell, heading,
camera/follow mode, roster, session overrides, and stored policy through
`GroundMovement.restore_position`. Delivery
generation, entry count, mover tick clock, route bookkeeping and diagnostics
start fresh at a closed boundary. This is calculated PORT_ONLY continuity, not
a native `.sav`, actor identity, or whole-world restore.

The same terminal also accepts explicit `load` at a closed, settled boundary.
It reloads the terminal's configured checkpoint path in the SAME process: the
complete replacement (strict decode, configured-roster/admission checks and a
fresh `GroundMovement` application) is prepared and verified before the single
publication step, so a refused load keeps the old live session unchanged. A
successful load restores the represented values at a fresh closed boundary,
exactly as startup resume does, and the same command loop continues. Load
takes no path argument and refuses during an active page, unsettled movement,
or a malformed/corrupt checkpoint. Startup `--resume-checkpoint` and
in-process `load` share the same validated candidate/publication contract.

The same terminal also accepts explicit `restart` at a closed, settled
boundary. It prepares the configured fresh RL_5 session privately through a
data-only producer (packaged levels/scripts/sdb checks, fresh movement,
admitted fields, configured-save agreement, validated initial source page;
no person art, entity presentation, GUI or Tk) and runs the whole fresh
entry on a private scratch sibling through the same `_enter` contract as
startup; the live session moves only in a single non-fallible transplant.
Publication clears old policy/flags/overrides, reentry, resume, the movement
driver clock and route diagnostics, and resets delivery/presentation
generations; restart never reads the checkpoint file, so it is not Load. It
refuses with the live session unchanged during an active page, with an
argument, during unsettled movement, or when fresh preparation fails.
Iteration1433 drove one real child interactively through order→Save→[bytes
captured mid-route while parked]→restart→removal→settled walk[57,69]→pan→
current-marker talk 618 502→dismiss→argument-refusal→same-restart retry→
removal→Load→quit (exit 0, empty stderr, zero unexpected refusals): both
restart pages matched fresh startup exactly, Load discriminated a live
removal branch back to the saved code-1 branch, and the 1208-byte checkpoint
stayed byte-identical from the mid-route capture through quit. A second
child with an absent checkpoint path restarted and exited cleanly on EOF
without creating a file. Exact acceptance:
`runs/iteration1433-c096-r2-staged/acceptance.json`.
Iteration1435 re-drove the route under a project-local guarded authoritative
copy with active-page/malformed refusals and a transient guarded
`scripts.pak` removal (printed-inspection equality around refusal/failure;
restore compared against the guarded path itself in that run; same ordinary
restart retried successfully), a strict-reader field-by-field Load join, and
pre/post finite pins. Iteration1437 observed the same route in 18 genuine
`run()` segments with full printed-inspection equality and integer-`id()`
brackets plus an external tasklist module snapshot of a parked child (no
tk/tcl/audio/game/DXWnd modules). Iteration1439 repairs those two records:
persisted full `snapshot()` dicts per segment, retained-reference `is`
comparisons, and the restore comparison against the authoritative
`C:\re\zlato2game` original. Exact acceptance:
`runs/iteration1439-c096-r5-joined/acceptance.json` (supersedes the
1435/1437 observer records for the identity/restore claims above).

Admission is re-resolved from the configured packaged level per load, not
from mutable live membership, so a valid load while currently absent
(including an immediate repeated absent load) is admitted. Publication
clears live-only derivations (no retained policy result; member decisions
re-evaluated; movement driver clock rebased to 0), matching startup resume.

The Iter1295 fault acceptance injects a one-shot `os.replace` failure into the
real atomic writer and a failure at the actual `restore_position` application
edge. Save failure preserves the full session snapshot and prior checkpoint
bytes, and removes the temporary file. Restore failure exits before admission
or session publication; after restoring the injected callable, the same
consumer process retries ordinary resume successfully. Exact acceptance:
`runs/iteration1295-c072-checkpoint-faults/attempt4/acceptance.json`.

The Iter1296 final loader matrix separately refused a profile-corrupt and a
truncated checkpoint in the actual CLI, then restored the accepted checkpoint
byte-for-byte at the same path and resumed each through a fresh ordinary reader.
It also truncated only the guarded project copy of required `Saves/slot1.sav`,
observed the short-header refusal, restored every copied input and resumed
through the restored copy. All six CLI processes had distinct PIDs; the
pre/post product, observer, host configuration, resource and checkpoint pins
matched. This remains calculated PORT_ONLY behavior. Exact acceptance:
`runs/iteration1296-c072-final-loader-matrix/attempt3/acceptance.json`.

Iteration1299 exercised the configured terminal save path in an actual writer
process (PID16544) and a distinct fresh ordinary reader (PID22964); both exited
0 with empty stderr. The writer reached source reply keys `[4391, 4443, 568]`,
settled at `[57,69]`, and saved the existing schema-2/profile checkpoint
(1230 bytes, SHA-256
`18a08eec3448c80d0785622aee87f57cfe16c2b022b4b7f08ab8ae3703f2b98c`). The
reader restored camera `[156,294]`, cell `[57,69]`, and the one-member code-1
party. Repeated inspection did not mutate the boundary; pan moved the
camera-derived marker `[618,502]` to `[598,502]`, the stale target refused
unchanged, and the current target traversed the expected source pages. The
checkpoint bytes remained unchanged. Fresh movement/delivery counters were
zero; the CLI does not expose entry count, separately asserted by the session
test. This remains calculated PORT_ONLY behavior, not a native save or
whole-world restore. Exact acceptance:
`runs/iteration1299-c073-fresh-reader/attempt3/acceptance.json`.
Iteration1300 completed C073 step4 in accepted attempt5. The progressed
consumer resumed the accepted Iter1299 boundary. At the closed party-repeat
boundary, the harness disconnected only the terminal's imported
`zemfira_target_hit` binding; the complete immediate snapshot stayed equal.
The exact callable was restored before the same `talk 618 502` command retried
in PID11880, which reopened `[15090,15088]` with one companion. A separate
actual CLI (PID23060) refused startup with exit2 and empty stdout after only
the guarded project copy's required `Data/scripts.pak` was moved aside; stderr
identified its missing path. SHA-256
`25c2cf44dc3b45b6a1cc5cf0ff768efa9b4b76032fa590bc99018e6daa5aab46` was
restored byte-exactly at the same path. A fresh CLI (PID8424) then completed
the ordinary route through source keys `[4391,4443,568,6645,900]`, including
the party-repeat target page. Guarded inputs and configured authoritative
`scripts.pak` matched their pre-run bytes. No product-source behavior changed;
the permanent target-disconnect regression passed. `python -B tests/run_all.py`
reported 14 terminal tests and 595 total; the terminal floor is14. This remains
calculated PORT_ONLY behavior. The C073 final finite pin gate is open; the
whole project is incomplete. Exact acceptance, all attempts and initial path
failure:
`runs/iteration1300-c073-target-recovery/attempt5/acceptance.json`,
`runs/iteration1300-c073-target-recovery/invocation-attempts.json`, and sibling
attempt directories.
Iteration1301 completed C073 step5 in integrated actual-consumer attempt2 (`runs/iteration1301-c073-final-integrated/attempt2/acceptance.json`). The ordinary CLI PID19144 exited0 with source keys `[4391,4443,568,4391,4443,568,6645,900]`; current-camera targeting moved from stale `[598,502]` to `[618,502]`, then to `[598,460]` after the progressed walk. A distinct configured writer/reader pair (PIDs22664/464) both exited0 on the unchanged supported checkpoint (1230 bytes; SHA-256 `18a08eec3448c80d0785622aee87f57cfe16c2b022b4b7f08ab8ae3703f2b98c`); all nine checkpoint resource identities matched the pre-child pins. At the closed party-repeat boundary, the injected target-hit failure in PID17248 preserved the complete supported snapshot and exact callable, then retried the identical talk (source keys `[6645,900]`). The actual guarded loader PID5260 refused the required missing project-copy `scripts.pak` (exit2, empty stdout); SHA-256 `25c2cf44dc3b45b6a1cc5cf0ff768efa9b4b76032fa590bc99018e6daa5aab46` was restored byte-exactly at the same path. Fresh ordinary CLI PID23288 then exited0 with keys `[4391,4443,568,6645,900]` and two party-repeat pages. All pre-first/post-last product, observer, host configuration, name, PAK, save, movement, terrain and occupancy pins matched.

Attempt1 remains retained: all consumer and pin checks passed, but a harness finalizer mislabeled the complete run `INTERRUPTED`; corrected finalization and a full rerun passed in attempt2. This is calculated PORT_ONLY behavior, not native runtime, live actor identity/proximity, native save parity or whole-world restoration.

The final harness passed `python -B -m py_compile runs/iteration1301-c073-final-integrated/acceptance.py` and `python -B tests/run_all.py` (595 tests, including14 terminal tests; floor14).

Iteration1302 added the remaining authored Zemfira order rows to the same
foreground-free CLI: reply4462 stores code0 (`CMD_ALLY_DO_NOT_FIGHT`) and
acknowledges through4512/568; reply4502 closes without changing policy, flag,
party, overrides, or movement. Actual stdin/stdout runs also switched back to
code1, preserved its supported flag1, removed/re-added the companion without
duplication, and exercised current-versus-stale marker targeting. A settled
code0/flag1 schema-2 checkpoint was saved by one process and consumed by a
fresh reader; code1-after-code0 retained flag1 and was saved/read again.
Malformed code0/no-flag and code1/flag2 checkpoints refused with exit2 and no
stdout. Disconnecting the code0 effect edge preserved the full snapshot; after
restoring the exact callable, the same row retried successfully. A guarded
project copy refused a missing `Data/scripts.pak`, then restored it byte-exactly
at the same path and passed a fresh order/cancel route. All pre-first/post-last
product, observer, host/name/configuration, PAK/save, movement, terrain and
occupancy pins matched. Attempts and exact streams are retained under
`runs/iteration1302-c074-order-menu/`; product evidence is
`evidence/product-iteration-1302.json`. This remains calculated PORT_ONLY
behavior, not native dialogue/actor identity, AI motion, or native save/world
parity.

Iteration1303 keeps the same foreground-free CLI and admits one new
calculated boundary: an explicit save AFTER ordinary `900` removal with an
empty roster, the reached `L23_zevfira_povtor=4.0` session override, and the
retained named order/flag (`code0/flag1`, `code1/no-flag`, or
`code1/flag1`). The shared codec still refuses foreign roster members and
foreign off-roster policy keys; only the admitted `L2_1.P143_Zemfira` order
may be retained while absent. A distinct fresh ordinary reader restores the
absence, reunites exactly once through current-camera `15090` talk (which
writes `HeroHasParty=2.0`), and may dismiss/walk/talk again while the
`15090` repeat sticks. One-member checkpoints, invalid-boundary refusals,
same-process save retry, and guarded required-source restore keep working.
Exact acceptance: `runs/iteration1303-c075-absent-boundary/attempt3/acceptance.json`.

Iteration1452 (RE-C098 r2) admits the second calculated save boundary: an
explicit save AFTER the authored `15088` reunion close, whose packaged D143
script writes `L23_zevfira_povtor=10.0` and closes with the member retained
(the `15090` re-entry page issues `RS_AddToHeroPartyName`, so the roster is
back to `L2_1.P143_Zemfira`). The checkpoint kind is `reunion`
(`povtor=10.0`, with or without `HeroHasParty=2.0`, member present); the
ordinary `load` restores that state exactly, and a later talk re-enters the
authored initial page `886` because `povtor` reads 10.0 rather than 4.0.
No new slot, schema or gate widening. Joined acceptance:
`runs/iteration1452-c098-r2-producer/acceptance.json`; regression test
`tests/test_zemfira_terminal.py::test_post_reunion_state_is_a_savable_round_trip_boundary`.

Iteration1453 (RE-C099 r1) admits the same `reunion` boundary in the
ordinary Tk RL_5 viewer classifier
(`replay/input_play.py:_rl5_checkpoint_reentry_kind`), so a reunion save
written by the viewer's own Save control is loadable by its own Load
control. The real viewer was driven at both fitted scales: order
(4391→4443→568) → Save#1 (authored return, code1 kept) → 886 → 6645 → 900
removal → 15090 → 15088 reunion close → Save#2 (`povtor=10.0`,
`HeroHasParty=2.0`, member, code1) → faulted Load refused with bytes
unchanged → retried Load applied (kind `reunion`) → Save#3 byte-identical
to Save#2 → authored page 886 again → dismiss → visible Quit; a no-Save
companion leaves its checkpoint absent. Both scales (1024×768 and
512×384) passed 13/13 checks with nine screenshots each; classifier
parity with the terminal is pinned by
`tests/test_rl5_checkpoint_boundary.py`. Acceptance:
`runs/iteration1453-c099-tk-viewer/acceptance.json`.

Iteration1306 (RE-C075 r2) exercised code0→code1/retained-flag1→900
and a fresh reader, plus an atomic `os.replace` failure and guarded-source
recovery. **Superseded qualification:** the fault arm called private session
methods rather than ordinary stdin, and the observer did not compare every
represented field or capture all required child identities and inputs.
The original integrated acceptance remains open. Historical observer:
`runs/iteration1306-c075-r2-arms/attempt1/acceptance.json`.

Iteration1307 exercised the post-reunion settled save/read boundary.
In the bounded terminal, `15090` offers no reply: after dismissal and
re-entry, it appears again, and two attempts to select row 1 were refused.
This establishes no route to a second `900` through those supported
controls; it does not establish native or whole-graph unreachability.
The observer did not compare every represented field or capture process IDs.
Run evidence: `runs/iteration1307-c075-r2-honesty/attempt1/acceptance.json`.

Iteration1308 completes its actual-consumer milestone but not the full RE-C075
acceptance; no product source changed. Review r2 found the joined matrix still
needs code0-only absent save/read, old one-member continuation, post-reunion
save/fresh read, pre-reunion stale-target refusal, invalid checkpoint/live-command
refusals, and full writer/file/reader comparison in one observer. See active plan
r3 and `reviews/review-RE-C075-r2.md`. Actual ordinary processes reach
code0→code1/flag1→900 absence,
then a distinct reader walks, pans, follows and saves; a third process resumes
the absent checkpoint, walks/pans/follows, faults only the real `os.replace`
after temporary creation, proves full immediate session-snapshot equality and
unchanged prior checkpoint bytes, restores the identical callable, and retries
the same ordinary `save` in-process. A fresh reader compares every checkpoint
state field and fresh movement counters, then reunites exactly once. Guarded
source refusal, same-path byte-exact restore and fresh reunion use one explicit
configuration. `15090` offers no reply through the bounded terminal; two
supported row attempts are refused across dismissal/re-entry. This is bounded
terminal-only evidence, not native or whole-graph unreachability. Attempt4
passed its recorded 11/11 checks; actual argv, PIDs, stdin/stdout/stderr,
resource/input pins and runner exit are retained:
`runs/iteration1308-c075-r2/attempt4/acceptance.json`. Attempts1–3, including
the initial crash and assertion-only failure, remain preserved.

Iteration1309 (RE-C075 r3/G5/N3) completes the original integrated acceptance
without product-source changes. Final attempt5 passed 37/37 checks across20
actual CLI child processes; runner and independently observed finalizer exited0.
Distinct code0/flag1 and code1/flag1 absent writers/readers, progressed movement,
full stale-refusal equality, current-marker reunion/continued movement,
post-reunion save/fresh read, the old one-member path, five invalid-checkpoint
refusals, and live malformed/out-of-range/unoffered/active/stale refusals passed.
The actual publication fault preserved the full immediate snapshot and prior
good file, cleaned its temporary, restored the exact `os.replace` callable,
retried the same ordinary save, and passed a distinct fresh-reader join.
Guarded required-source refusal, exact same-path restore and same-environment
fresh continuation passed. Pre-first/post-last product/observer/input pins
matched; `python -B tests/run_all.py` passed all604 tests. Exact evidence:
`runs/iteration1309-c075-r3-integrated/attempt5/acceptance.json`.
Attempts1–4 remain preserved as harness-only invocation/assertion corrections.
This is calculated PORT_ONLY evidence, not native behavior or whole-graph
unreachability. The early review closed C075 COMPLETED; archive-before-reset is
verified. Its closed-cycle result remains a required precondition for the C076
successor start. The whole autonomous RE project remains incomplete.








Iteration1281 exercised the actual process over stdin/stdout. The standard
route selected generated keys `0x3551, 0x31AD, 0x31B4, 0x31B7, 0x31C9,
0x3583`; it retained owner item reference1019/amount1 and Journal key482 dated
`11.05.1124`, then ran one retained `0x321A` repeat without duplicate diary
rows. A separate compiled branch selected `0x3AAD` before `0x3583` and reached
the same supported owner/Journal state. Invalid row and EOF returned cleanly
without choosing a reply. This remains PORT_ONLY calculated behavior, not native
dialogue or side-effect parity. Transcripts, exact archive/member pins,
evidence/screenshot pins, and exit checks:
`runs/iteration1281-c064-kotar-terminal/attempt3/acceptance.json`.

Iteration1282 completed both recovery gates in actual foreground-free processes.
The connection arm selected generated `0x3583`, disconnected only the
`prepare_calculated_kotar_close` call edge, observed item1019 count0 and no
Journal before settlement, restored the exact function object, and retried in
the same process; one close then yielded item1019/1 and Journal key482 dated
`11.05.1124`. Separately, a run-local host config pointed at guarded project
copies. Temporarily disconnecting `guarded-input/Data/scripts.pak` caused a
readable startup refusal (exit2, no admission); its exact bytes were restored
at the same path, and a fresh process completed the standard route/repeat and
separate `0x3AAD` branch. All four configured archives were hash-identical
before/after, and the foreign working directory stayed empty. Complete inputs,
exits, transcripts and hashes:
`runs/iteration1282-c064-kotar-failure-gates/attempt3/acceptance.json`. No Tk
or native game was launched.

### Terminal checkpoint continuity (PORT_ONLY)

The terminal reuses `KotarSessionCheckpoint`, the strict
`calculated-kotar-closed-session-v1` codec, the source-derived resource binding,
and atomic file replacement. Type `save` only at `closed_initial` or
`closed_repeat`. The default file is
`runs/port-checkpoints/kotar-l1_3-v1.json`; `--checkpoint-path PATH` selects
another project-local destination. Start a fresh process with
`--resume-checkpoint PATH` to reopen a checkpoint. Without an explicit
`--checkpoint-path`, later `save` commands on a resumed session target the
resume path.

```text
python -m replay.kotar_terminal --checkpoint-path runs/port-checkpoints/kotar-l1_3-v1.json
python -m replay.kotar_terminal --resume-checkpoint runs/port-checkpoints/kotar-l1_3-v1.json
```

### Ordinary placed-dialogue terminal (PORT_ONLY, no window)

`replay.placed_terminal` is the foreground-free consumer for a packaged placed
person. It resolves the target from the level record, prints the authored phrase
and reply text, publishes through the shared `present_placed_dialogue` path and
commits a reply's returned variable writes to the live session exactly once.

```text
python -m replay.placed_terminal                 # packaged l93_4 guardian at (103,122)
python -m replay.placed_terminal --level l93_4 --x 103 --y 122
```

Commands: a reply key shown on the page, `open` (source-derived reentry from the
committed overrides), `dismiss`, `inspect` (the live session, committed
overrides and published page), `help`, `quit`; EOF closes the session.

Measured: page 10082 shows `Меня ждет суд...` with replies `10086` and `568`;
reply `568` closes and commits `soul_povtor=2`; a later `open` evaluates the
packaged source *with* that override and shows page **10090**; reply `10086`
opens page **10133**, and `568` from there closes without a page. Malformed,
unknown and unoffered commands are named refusals that leave the published page
and the committed overrides untouched, and a publication-edge failure is a named
refusal whose candidate is withheld.

`inspect` also reports the shared delivery (`generation`, `active`): a close or a
dismissal retires it, and a new page re-activates it at the next generation.
Handing the terminal a scripts pak that does not carry the person's dialogue
member refuses with `authored dialogue member is not packaged` before any page —
that is a missing required source, distinct from an unresolvable target.

The terminal also owns a calculated Hero current-owner ledger when a selected
placed reply carries a supported Hero item move. The source-backed `l10_1`
candidate at `(210,125)` reply `7629` uses the three-argument
`RS_PersonAddItem` shape (`0x05000004`, `Hero`, `SWR_1_02_1`, `1`); it creates
the packaged template record `kind=0`, `item_reference=532`, `amount=1` (flags
`132`, stack limit `1`) over the calculated fresh money owner. `inspect` reports
`current_owner` with raw rows and the packaged technical name; the move is
prepared privately, published/committed once, and reentry/dismissal does not
duplicate it. A missing item-template source refuses with
`item owner preparation refused: ...` without moving the owner/page. The existing
guardian checkpoint refuses an item-bearing calculated owner instead of
serializing or dropping it.

### Selecting a displayed choice by ordinal

`replay.placed_terminal` prints a `Choices:` line for every published page, mapping
each displayed choice to its packaged source key:

```
Choices: choose 1=7628, choose 2=7629, choose 3=7630
```

`choose <n>` selects the entry at that 1-based position of the current page's
structured reply order and reports `Choice <n> -> reply <key>`, then the resulting
page. Non-positive, non-numeric, missing, out-of-range and no-page requests are
refused with the live state unchanged. A bare reply key (for example `7629`) remains
the advanced source-key interface and is not an ordinal alias; the mapping always
reflects the page that is currently open.

### Authored ally orders

An authored `RS_AllyCmd` order (for example the offered Zemfira order route: 4391 →
the order page → 4462 `CMD_ALLY_DO_NOT_FIGHT` or 4443 `CMD_ALLY_ALL_TARGET`) is now
installed into the shared session's stored ally-policy state for the byte-exact
current roster member, alongside the existing party/item effects, through the
native-backed `party.AllyPolicyState` model. `party` shows each member's stored
`code`, `name`, `flag`, bounded native `readback` and the one supported decision
(`FLEE` for an explicit zero order with flag 1; `unsupported` otherwise). Unset,
zero and one remain distinct; nothing is recomputed from the roster, and no native
combat/target/LIFE decision is claimed. Unknown members or policies refuse the whole
transition. A checkpoint save refuses while stored ally orders exist (the schema
does not represent them), and loading a checkpoint now refuses on exactly the same
ground and before the file is read: otherwise a checkpoint that never held orders
would install a replacement world state beside orders it cannot describe. Both
refusals name stored ally orders and leave the live state, the identity and the
checkpoint bytes untouched. Restart discards the orders while keeping the checkpoint
path and bytes.

### Reading the live party

`party` prints the current admitted roster without evaluating or publishing a page:

- `Party (PORT_ONLY admitted roster; not native presence):`
- one line per companion in current order with its exact packaged member id, or
  `members: (none)` for a supported empty roster;
- `companions: N` and `total including Hero: N + 1`;
- `last authored result: <value>` or `unset`.

A stored order that survives for a member who is no longer in the roster is
reported after the roster as an explicitly **noncurrent** diagnostic:

- `retained orders (noncurrent, inactive; NOT an active companion and NOT counted
  above):` then one ` <person>: code=<code> flag=<flag> active=no` line per
  retained order;
- the roster counts keep excluding it (`members: (none)`, `companions: 0`,
  `total including Hero: 1`) and no decision is printed for it, because nothing is
  active;
- `party_readout()` exposes the same records as `retained` with `active: False`,
  and reading them neither clears nor migrates the stored map.

When the level has no roster authority the readout still reports stored orders,
because their existence is known state even though *membership* is not:

- `retained orders (membership unavailable, inactive; NOT an active companion and
  NOT counted above):` with the same `code`/`flag`/`active=no` lines;
- the roster lines stay `unavailable` and `party_readout()` returns
  `membership: 'unavailable'`, so an unknown roster is never presented as empty.

A failure inside the readout refuses at the command boundary —
`Refused: party readout failed: <error>; state unchanged.` — instead of escaping
the command loop, matching every other command's refusal channel.

A level with no packaged party authority prints `roster: unavailable` (never an
empty roster or zero companions). The last authored result is the stored native
command result, not a re-computation from the current membership. `inspect` keeps
its JSON form and the command is read-only: it does not open, reply, commit, save
or change files. `party` takes no arguments.

### Selecting a speaker by packaged identity

`speakers` lists the current level's supported placed speakers, one per line, with
its position, exact packaged `person_id`, display name and dialogue member. A
unique identity is shown as `select=speaker <person-id>`; duplicated ids are
marked ambiguous. `speaker <person-id>` publishes that single current-level
placement through the same transactional selector as `speaker <x> <y>`, which
remains the advanced coordinate form. The match is exact: no display name,
case-folding, prefix or nearest-position fallback. Unknown ids, ids from another
level, active-page attempts and genuinely duplicated ids are refused with the
live state unchanged, and both forms require a closed boundary.

### Guardian progress checkpoint (explicit, no autosave)

```text
python -m replay.placed_terminal --checkpoint-path runs/port-checkpoints/guardian-l93_4.json
python -m replay.placed_terminal --resume-checkpoint runs/port-checkpoints/guardian-l93_4.json
```

`save` writes only at a **closed** boundary (an open page refuses and writes
nothing) and only when a checkpoint path was selected; `quit`/EOF never autosave.
The document is `schema 2`, profile
`calculated-placed-guardian-closed-progress-v2`, `boundary "closed"`, and holds the
level/target/area/seed identity, the **session block** (`day_night`,
`days_from_beginning`, `dialog_enabled`, `seed`), the numeric committed
overrides, an `evaluation_sha256` over the packaged grant census and the sha256
of **four** members the evaluation reads: the configured save, the `.lvl` member,
the authored dialogue member and the consumed phrase table. It holds no view,
presentation, delivery, last-reply or process/timing data. The profile admits
exactly one target — `l93_4` at `[103, 122]` in `RL_5` — and refuses any other.

A writer that answers `568` (committing `soul_povtor=2`), saves and exits leaves
**837 bytes** (schema 2); a **different** process resuming those bytes shows page **10090** with
reply 568 instead of the startup page 10082, and the file stays byte-identical
through inspect/open/dismiss/quit/EOF. A corrupt file, a foreign profile, a
resource mismatch, an identity mismatch or a missing file refuses with exit code 2
on stderr and publishes no page.

Limits: this is calculated PORT_ONLY dialogue input. The target (103,122) is
explicit packaged target selection, not a moved hero; native actor admission,
proximity, movement, timing, audio, native RNG and native variable persistence
are not claimed.

The path boundary lives in `replay/placed_checkpoint.py` (`resolve_path`, used by
`save_checkpoint` and `read_checkpoint`), so calling the module directly is
refused too; the path must be under the project root and outside immutable input
roots. Resume then checks the existing exact resource/item identities before
restoring a settled phase; refusal never falls back to a fresh session. The
checkpoint preserves the modeled Hero, inventory, script state, Journal, clock,
and synchronized closed delivery generation. Save intentionally updates the
modeled clock; resume rebases its process-local monotonic tick, so process
downtime is not charged. Only explicit `save` writes; quit and EOF never
autosave. This is calculated PORT_ONLY continuity, not a native `.sav` or
whole-world restore.

The same terminal also accepts explicit `load` at a closed boundary. It
reloads the terminal's configured checkpoint path in the SAME process: the
complete replacement (strict decode, resource identity and admission checks)
is prepared and verified before the single publication step, so a refused
load keeps the old live session unchanged. Startup `--resume-checkpoint`
and in-process `load` share the same validated candidate/publication
contract. Load takes no path argument and refuses during an active page,
malformed input, or a corrupt checkpoint.

Actual admitted inputs (verified `2026-10-28`, read-only): the four packaged
archives `levels.pak cda3a13d…0e240767614`, `scripts.pak 25c2cf44…5aab46`,
`sdb.pak f1c9110c…e69bf`, `items.pak 37bf69c8…34b9e0`, plus the two evidence
fixtures the anchor producer reads (`evidence/scenarios/startup-kotar.json`
with native runtime provenance and
`evidence/scenarios/kotar-stage2-selection.json` carrying the captured
`Вертас` display name). Checkpoint identity binds the exact packaged
members (`l1_3.lvl`, dialogue resource, `hero_items.inv`, dialogue/diary/
tech-names tables, `items\data\<reference>.itm`). Native `.sav` files and
the RL_5 `rl5-hero-name-capture.json` are NOT consumed by the Kotar
admission path. Publication replaces owner, clock, quests, diary, script
state, delivery, both presentation counters, phase, and admission from the
prepared candidate in one step.

### Kotar terminal clock (PORT_ONLY)

The terminal exposes the calculated clock with `clock` (status),
`clock hold`, and `clock resume`. Hold accounts running time through its
action via the existing `GameClock.hold_at`, then stops; resume refreshes
the tick baseline via the existing `start` without charging held elapsed
(measured: a 2.0s held interval advanced `last_tick` by ~2001ms while the
modeled `1124-05-11 06:12:02.280` snapshot stayed identical). Duplicate
hold/resume refuse with state unchanged. Earning while held keeps
enqueue-time dating; held `save` refuses under the strict active-clock
codec with no bytes written; after resume, explicit save and fresh startup
resume retain the represented calendar and earned dated rows. Existing
explicit `load` can replace a held live session with the checkpoint's
active clock. Quit/EOF/status/hold/resume never autosave.

### Kotar terminal restart (PORT_ONLY)

The terminal accepts explicit `restart` at a settled `closed_initial` or
`closed_repeat` boundary. The complete fresh replacement (owner, clock,
quests, diary, script state, page, delivery, both presentation counters
matching the fresh delivery generation) is prepared from real configured
inputs before any live object is touched; active-page restart refuses
without mutation. Successful restart publishes the fresh source-backed
page with initial money, no earned item1019, and no retained repeat
capability from the old run. The configured checkpoint path is never
written by restart; restart/quit/EOF never autosave. This is a calculated
fresh scenario in the same process, not a native New Game or world reset.

Iteration1283 exercised real terminal processes over stdin/stdout. The fresh
session selected generated replies `0x3551, 0x3AAD, 0x3583`, saved
`closed_initial`, and a fresh resume inspected Hero money1000, item1019/1, and
Journal root482 with child483 dated `11.05.1124`. A second resume selected
`0x321A`, saved `closed_repeat`, and a third process reopened and inspected it;
repeat/current-row input, quit, and EOF left the checkpoint bytes unchanged.
The active-dialogue save refusal also preserved an existing good checkpoint and
the fresh live owner. Process transcripts and structured checkpoint:
`runs/iteration1283-c065-terminal-checkpoint-continuity/`; permanent consumer test: `tests/test_kotar_terminal_checkpoint.py`.

Iteration1284 exercised two actual refusal/restoration gates with a persisted
`closed_initial` checkpoint and guarded project-local PAK copies. Truncating the
checkpoint at its guarded path caused exit2 with no stdout/session; restoring its
original bytes at the same path allowed a fresh process to inspect Hero,
money1000, item1019/1 and Journal482 dated `11.05.1124`. Separately, moving only
guarded `Data/scripts.pak` away caused exit2, no admission, and named the exact
missing path. Restoring the archive byte-exactly to that path allowed a fresh
process to resume and inspect the same owner/Journal. All four configured
authoritative archive hashes and all guarded copies matched before and after;
neither private caches nor the resolver were reset/replaced. Five child-process
records, commands, exits, stdout/stderr hashes and field checks:
`runs/iteration1284-c065-kotar-restore-gates/attempt1/acceptance.json`.
Iteration1285 exercised the remaining C065 connection-only application edge in a
separate Python process from an empty foreign working directory. After strict
loading decoded the valid `closed_initial` checkpoint, a one-shot disconnect at
the terminal `_restore` call edge made the first `main()` return2 with empty
stdout and no owner/clock/Journal fields published on its failed candidate. The
checkpoint bytes remained unchanged. Before raising, the injector restored the
exact original `_restore` function object. An ordinary second `main()` call in
the same process used that callable to resume and inspect Hero, money1000,
item1019/1 and exactly one Journal482 row dated `11.05.1124`; no autosave or
duplicate row. The child process exited0 after completing the retry. All four
source PAK, pinned code and checkpoint hashes matched before/after; no cache
reset, resolver replacement, Tk import or native game. Process/field record:
`runs/iteration1285-c065-kotar-application-edge/attempt1/acceptance.json`.
All C065 r1/G5 acceptance gates now pass; the mandatory review is due after
Iteration1285. Calculated PORT_ONLY only; no native save or whole-world parity.

Registered `D_CloseDialog` (`0x01000005`, `1403FC60`) sets context `+0x5528`
only after its argument gate and with a non-null active script. The selected-reply
consumer `1402C6A4` checks its keyed caller against context `+0x2D4` before
calling `14043A74`. Active reply preparation `14043220` increments `+0x2C0`
before VM evaluation. The close branch resets the flag, calls `14044000` to
release the active script, clears the presentation block and retains the new
generation in its first word.

The flag is **not a unique cause of an empty header**: a no-output VM result can
also produce zero phrase/reply count while keeping the active context. Native
close-setter suppression distinguishes those cases by context release/return;
generation suppression makes the Client treat the clear as an unchanged record.
The model supports the eligible closing branch, not guessed no-output behavior.

`runs/iteration931-close-delivery/execute_close.py` executes the actual admitted
reply, prepare, command and cleanup bytes with controlled VM, numeric-service,
argument-gate, auxiliary-resource and destructor boundaries. Six generation
cases include uint32 wrap; inactive/gate controls and two restored ablations
remain separate from native-game execution. The computed6→7 prefix agrees with
the independent captured terminal record, which is not an implementation input.
The actual Tk reply chain verifies closed caches, released modeled context,
retained reference1019/amount1 and the dated road journal.

Only the three-word presentation prefix is produced. Actor/auxiliary fields,
audio payloads, full wire serialization, actor/client admission and host delivery
cadence remain unsupported. Iteration934 calculates the admitted reset and first
generation; Iteration935 supplies the three initial inputs from packaged declarations.
Known row/name bindings remain explicit limits. Seed1 inventory bootstrap, actor art/placement and HUD layout retain
existing PORT_ONLY limits. Evidence: `evidence/product-iteration-931.json`.

## Calculated normal dialogue output (Iteration932)

Calculated Kotar continuations now publish their own
`(next_generation, phrase_word, reply_count)` prefix through the real Client
presentation receiver. They no longer send a captured normal-page record or
reseed generation from each matching anchor. Ordered phrase/reply content comes
from the packaged CScript evaluator. Native anchors remain independent
comparisons and explicit limits on known visible/selectable row bindings.

The newly linked `D_Say/01000004/1403FC10` calls `14043D44`, which frees the
previous output list and inserts the raw phrase word. `D_Answer` appends through
`14043CF8`; nodes preserve raw uint32 words, duplicates and order. Reused native
reply preparation increments generation before VM evaluation, copies the first
word as phrase and sets count to list length minus one. Non-close reply cleanup
frees nodes without releasing the active script. An explicit zero/zero normal
output can clear Client presentation while retaining Server context; it is not
automatically a close.

Ten real Server-byte outputs cover the five calculated Kotar shapes, consecutive
list reset/count shrink, duplicate replies, generation wrap and raw-word edges.
VM/numeric/argument-gate/heap/auxiliary boundaries are controlled, not full native
game execution; arbitrary high numeric literal coercion remains unproven.
Reset/generation ablations fail independently. The real packaged five-page chain
matches five retained native prefixes, then the existing close produces ID7.
The actual Tk controls also complete with every non-initial anchor generation
poisoned: calculated IDs remain2..6, close7, with the existing item/quest/dated
journal effects intact. Screenshots were inspected and own Quit completed.

Actor/client admission, full reply payload serialization, native callback
selection, unrestricted row binding and host timing remain open.
Evidence: `evidence/product-iteration-932.json`;
`runs/iteration932-page-production/` and `runs/iteration932-say-output/`.

## Calculated initial Kotar entry (Iteration934)

`_initial_kotar_page` executes the same resource-output/effects path as later
replies. Native binary loading allocates nodes in stream order and sets controller
`+0xB4` to pointer-array element0; the dispatcher starts there. The admitted open
reset from Iteration933 supplies LastPhrase0/LastAnswer0 and generation0. The
first generated prefix is `(1,0x40A2,1)`; no captured initial record is delivered.
The obsolete captured initial/reply controls and callbacks are removed.

Two no-reply native sessions reached the actual initial greeting. The first read
the two planned inputs. Complete evaluation exposed a third dependency after
the initial reply command: `L1_Svetlograd_n1_GetWeapon`. A second session captured
all three named inputs together twice: it, `L23_IvlisHome_HelpIvlis` and
`Kotar_povtor` each held numeric0. These independent observations remain in
`evidence/scenarios/kotar-initial-world-inputs.json`; Iteration935 removes that
fixture from production startup and reads the authored declarations instead.
The numeric getter reads the slot double unless its type word is3. Raw type words
were0 for the world inputs and1 for LastPhrase/LastAnswer; both snapshots were stable.

The initial path now uses native finite strict-less Tag11, strict-greater Tag10,
equality Tag7 and short-circuit AND Tag2. Tag10 was recovered only when full entry
evaluation required it after the first phrase. Unsupported variables/operators
and nonfinite numeric predicates still fail closed. Twenty-three actual native
predicate cases agree; making strict boundaries inclusive fails both equality
boundary cases, and restoration passes.

Actual Tk controls complete initial entry through farewell with every anchor ID,
including the initial one, poisoned: computed IDs1..6 then close7, with existing
inventory grant and dated road journal intact. Native and calculated greeting
screens were inspected. This restores admitted initial dialogue calculation,
not natural actor interaction, complete startup/world initialization, native
callback/wire parity, unrestricted choices, travel or save/load.
Evidence: `evidence/product-iteration-934.json`.

## Packaged initial Kotar world inputs (Iteration935)

Native `FUN_140017E0` loads the explicitly named
`scripts\dialogs_special\zlato_vars.scr` resource. Its integer arm reads the name
and signed integer, checks for an existing variable, registers a missing name as
kind0, then invokes the numeric setter with the declared value. Literal call
sites are `0x1400E993` in `FUN_1400E948` and `0x14035258` in
`FUN_140351EC`. The three needed declarations are authored `int … 0`, matching
the two retained initial-dialogue runtime samples' kind0/value0 slots.

`_kotar_initial_world_inputs(scripts_pak)` now parses those three declarations
from the actual archive. Missing, duplicated, mistyped or out-of-range declarations
fail closed; unrelated declarations are outside this supported subset. No captured
slot fixture or missing-name default supplies production startup values.
The actual GUI initial-to-farewell chain still calculates IDs1–6 then close7,
the existing item grant and dated journal entry with captured bootstrap reads blocked.

This replaces one captured world-input dependency, not native actor admission,
the complete variable grammar/world initializer, a census of all pre-dialogue
writes, new dialogue branches or new quest effects. Full wire/callback/pause,
equipment/combat/travel, completion invocation and persistence limits remain.
Evidence: `evidence/product-iteration-935.json`; `runs/iteration935-startup-state/`.



## Authored Земфира party contract and its re-entry (Iteration1063)

The D143 graph's reply 900 is three authored steps: the command `0x04000008`
with the single string argument `L2_1.P143_Zemfira`, the script write
`L23_zevfira_povtor = 4.0`, and `D_CloseDialog(0)`. The native Server.dll
registry function `0x14042464` registers `0x04000008` with the name pointer
`0x14091ADC` (`RS_RemoveFromHeroPartyName`, handler `0x14041E24`) and
`0x04000007` with `0x14091AC4` (`RS_AddToHeroPartyName`, handler
`0x14041D28`); the names were read from the authoritative binary through the
PE section map, so the effect is named from the registry and not from the
reply wording. The remove handler resolves the person by script name through
`FUN_1402914c`, locates the person's slot through `FUN_14027f7c`, tests the
party-membership bitset at `world+0x2568`, reads the party roster array at
`world+0x2564` and calls `FUN_14017134` with the person's party index.

Both native helpers end with `movl 0xf44(%edi), %eax; negl %eax; addl $0x4,
%eax`, where `world+0xf44` is the party roster count, so a party command
returns 4 - the party size. The configured RL_5 save holds
`HeroHasParty = 2.0`, which is 4 - 2 for the hero and Земфира and is the
positive control for the membership itself.

`replay/party.py` is the port-shaped roster: the admitted membership comes
from the packaged level record (in `levels\single\l2_2_1\l2_2_1.sef`
`L2_1.P143_Zemfira` is the only person with a `party\` inventory reference;
only six persons across the 261 packaged level records carry one), and the
two native commands change the membership. The roster is a real membership
set, not a success label: the removal empties it and the add-back restores
it. It does NOT model the native party formation or the companion's follow
behaviour, and a membership change moves no actor.

The strict evaluator now supports the two party commands, the
`L23_zevfira_povtor` write, the `HeroHasParty` variable and the tag-15
comparison operand. The native operator table shows that case `0xf` returns
the SECOND child's value, so the D143 re-entry gate is `HeroHasParty > 1.0`.

A later entry consumes the SESSION state, not the persisted rows: the D143
root selects its party page by `L23_zevfira_povtor == 4`, so reseeding the
persisted 10.0 would select the initial page 886 again. With the session
state the re-entry shows the authored page 15090 (reply 15088), the sound
`Zemfira\rada_tebja_videt.ogg` and the add-back to the party.

Actual Tk acceptance at scales 1 and 2 drives the whole loop through the
real viewer: the initial page 886, the topic reply 6645, the topic page
899/900, the authored reply 900, its close, and the re-entry with the party
page, the party roster restored and the movement resumed; every session ends
callback-clean. The reply rows stay calculated PORT_ONLY choices: no native
reply selection was ever observed.

This adds the authored follow-on effect of one reply. It does not add a
native party system, follower movement, the native reply result, the
`RS_AllyCmd` producer of the 4443 branch, the deeper topic branches, the
global-map dispatch, the live pose or native save/load.
Evidence: `evidence/product-iteration-1063.json`.

## Carried weight and the source-backed Hero attribute sheets (Iterations1088–1099)

The current owner's carried weight is a native-backed aggregate. The
client's actor proxy carries the carried weight in its own virtual slot
`+0x3C`: the proxy's constructor `FUN_120B3784` writes the vtable
`&PTR_FUN_12131340`, so the table is `0x12131340`, and that slot holds
`FUN_120B096C`. The accessor walks the actor's three equipment container
passes (the record's `+0x10` chain, the record's `+0x0C` and the proxy's
`+0xFC`) and, for every carried item that passes the membership bitmaps,
accumulates the item's weight field (`+0xB0`) TIMES the item's count
(`+0x14`).

`replay/inventory.py`'s `carried_weight` follows that rule: the packaged
0.1 kg weight times the item's amount, summed over the owner's records. A
record whose packaged weight cannot be resolved makes the WHOLE total
unknown - the function fails closed, so a partial total can never pass for
a complete one - while a resolved zero weight (the money) stays a
legitimate zero. The live inventory summary publishes the result as
«Carried weight: 1 native unit(s) (0.1 kg)».

The maximum carry stays unsupported. The native's maximum is the actor's
own formula (Strength x 20 + Agility x 20 + the derived base) with the
modifier rows, and the client reads the effective Strength and Agility
from the SERVER's actor record, not from a local sheet, so the port does
not publish a denominator.

`replay/hero_attributes.py` publishes the Hero's OWN packaged attribute
sheet, read-only. The native client reads `scripts\hero.scr` in the
function `FUN_1209d794`, walks its `name:` blocks and reads
`strength:`, `constitution:`, `dexterity:`, `perception:`,
`intelligence:`, `wisdom:`, `luck:`, `reputation:` and `experience:` from
the block it is asked for - the literal `Default` is what the client
pushes. The port reads the same packaged file and the same block, so the
values it shows are the native's own packaged numbers. The sheet is
admitted for the bound `Hero` owner only: a foreign owner, an unbound
owner or a missing/corrupt source is refused, and the refusal is shown
instead of a plausible default. The sheet has its OWN read-only label, so
selecting a current-owner record cannot overwrite it.

The sheet is the client-side Hero sheet, not the effective attribute the
maximum-carry formula consumes; the server-side join is not recovered.

Actual Tk acceptance at scales 1 and 2 shows the sheet in the live
viewer, proves it survives a selected record, ablates only the rendered
output while the producer, the owner and the gameplay stay live, restores
it in the same session through the ordinary control, refuses a REAL
missing packaged source (the session's own archive rebuilt without the
member) and recovers it with the SAME owner. The owner invalidation
clears the sheet.
Evidence: `evidence/product-iteration-1088.json` … `1098.json`.

`replay/hero_record.py` publishes the saved session Hero's OWN per-actor
attribute record - a different thing from the packaged template sheet
above. The native client keeps the Hero's sheet in a 71-dword block and
writes exactly those bytes to `Saves\<user>.hero`; the save's BT_HERO
root object holds the same block (`[3 dwords][71-dword record][LIFE]`),
so the SAVE carries the Hero's own record. The client's own sheet reader
`FUN_1209d794` writes strength, constitution, dexterity, perception,
intelligence, wisdom, luck, reputation, experience, skill_points and
person_points into that order, and the server's own person-script loader
resolves the same tags to consecutive actor-record dwords, so the
record's dwords 0..10 are the eleven fields in that order. The native's
own Russian panel labels read Сила, Телосложение, Ловкость, Внимание,
Мудрость, Интеллект, Удача - the game's "agility" (Ловкость) is the
THIRD field, and the second native attribute accessor reads the
constitution.

The record is admitted by the SESSION's own hero identity: the save's
BT_INFO user name must equal the admitted hero-name capture of the same
area and slot, so the RL_5 session's record is the admitted hero's and
no other character's values can be published for it. An absent or
ambiguous area and a foreign identity are refused with the reason, and a
missing or corrupt source fails closed instead of raising.

WHICH 71-dword record is the Hero's (iteration 1100 arbitration): a
BT_HERO chunk can hold more than one. The RL_5 save holds three - the
root object's block at body offset 3*4 and two more at body offsets
29529 and 32095. The root block is the Hero's own sheet: in the slot
that owns the client's own `Saves\<user>.hero` file it is byte for
byte that file except dword 43, and the other two are the SERVER's
records of the session's other actors (they carry 50/40 at d39/d40, the
server layout's radius_see/radius_hear, while the root record carries
0/0 in all ten slots). The 0xFFFFFFFF run marks an EMPTY optional
table, not a sheet - the RL_5 root record fills that table and carries
no run - so the record is never located by that run. The port locates
it in the root object, validates the client's sheet shape (the seven
attributes inside the native's 1..99 range), refuses a chunk whose
records cannot be told apart, and uses the client's own `.hero` file as
an independent arbiter when the tree holds one.
Evidence: `evidence/product-iteration-1100.json`.

The live viewer publishes the record in its OWN read-only label behind
its OWN ordinary control (`Show saved Hero attributes (READ_ONLY)`), so
a selected current-owner record cannot overwrite it. The published
values are the Hero's own STORED sheet values; the native's effective
values additionally apply a modifier lookup over the actor's property
rows and a bonus field that the save does not carry, so no effective
value and no maximum carry are shown.

Actual Tk acceptance at scales 1 and 2 shows the record live, ablates
only the rendered connection, refuses a REAL absent source, a REAL
truncated source and a foreign identity, and restores each in the same
session with the same owner.
Evidence: `evidence/product-iteration-1099.json`.

## The EFFECTIVE Strength and Constitution (Iterations1101–1103)

The native's attribute accessors do not read the sheet. `FUN_12020620`
(the strength) and `FUN_120205B8` (the second attribute, the
CONSTITUTION slot) read the actor proxy's SERVER record and then apply
the modifier lookup `FUN_1201B1C4` over the proxy's 0x14-byte rows, the
proxy's bonus field and the runtime upper clamp. The lookup's term
rules are exact: flag `0x40` is a flat term (`+ the row value`), `0x80`
is a percent term (`+ the row value * 0.01 * the input`) and `0x100`
replaces the result with the largest-magnitude row value and discards
the other terms; the same flags word carries the applicability bits
`0x02`/`0x04` (the proxy's float at `+0x3C` must be 1.0 or 0.0), `0x08`
(the packed four-bit level range) and `0x200` (never apply). The
rounding is the native's own: 0.5 above zero, -0.5 otherwise,
truncated toward zero.

`replay/hero_effective.py` implements that model and reads its inputs
from an ADMITTED capture (`evidence/rl5-hero-effective-capture.json`),
which is pinned to its area, slot, actor, receiver global, client and
save digests. The capture also carries the NATIVE'S OWN seven values -
the ones the native's own panel producer computed - and the module
REFUSES to publish an effective pair unless the model reproduces them
exactly. While the capture carries no native values, the live label
names the refusal instead of showing a plausible effective number.

The inputs are RUNTIME values of the native's actor proxy, and the
proxy is reached through the KNOWN RECEIVER global `DAT_12110EFC`
(whose object is the proxy: its vtable is the one the proxy constructor
writes). The native's own values live at the client global
`DAT_121109A8+0x08`/`+0xC0` and are filled when the heads interface is
drawn; that interface could not be opened with the available input
surface, so the effective pair is computed but NOT yet published.
The stored sheet values and the effective pair are never substituted
for one another, and the sheet is not an evaluated capacity.
Evidence: `evidence/product-iteration-1101.json`, `…-1102.json`,
`…-1103.json`.

## RL_5 scene overview camera navigation (RE-C085, PORT_ONLY)

The RL_5 viewer exposes a resource-backed scene overview of the SAME decoded
scene (RL_5 1200x1062) with the live camera rectangle and mover marker
(`replay/scene_overview.py`). A pointer click selects a clamped camera view
through the shared `GroundMovement.pan_camera` action; it never moves an
entity or reveals native state. The decoded+fitted backing is cached per
scene/size; refresh draws only live overlays. Context gates cover walking,
done, dialogue, inventory, scene change, and competing windows.

Headless acceptance (attended session, no GUI pixels claimed):
`runs/iteration1400-c085-cached-drive/viewer-scale1/acceptance.json` (17/17:
fitted cache, overlay-only refresh, shared-action landing, two views incl.
edge clamp, movement arrival at (74,81), Zemfira projection, refusals,
shared-edge fault retry). Order route verified separately:
`runs/iteration1401-c085-order-route/viewer-scale1/acceptance.json` (6/6:
entry, order topic/page, policy command, branch application with readback,
close). Full suite 655 green. No native minimap/fog-of-war semantics.

## Kotar terminal initial dismissal and source reentry (RE-C086, PORT_ONLY)

The foreground-free terminal exposes `dismiss` and `reenter` for the
UNANSWERED, effect-free initial page only. `dismiss` retires the active
viewer page through the shared `DialogueDelivery.dismiss_port_only`
contract and synchronizes delivery/presentation generations. Ordinary reply,
close, and retained-repeat transitions also keep the shared IDs joined. It
selects no reply, applies no farewell, and preserves owner/script/quest/diary/clock.
`reenter` regenerates the initial page from retained owner/script inputs
through a fresh active generation; it is not a checkpoint load, fresh
restart, or reusable stale reply. Later pages, selected replies, and
closed phases refuse both commands without mutation. A real injected
clear-edge failure preserves the full snapshot; exact restoration plus
same-command retry succeeds once.

Evidence: final joined child `runs/iteration1406-c086-joined/acceptance.json` (22/22);
`process.json` and `observations.json` record exit0 and all32 synchronized
delivery/cache/mirror boundaries; `evidence/product-iteration-1406.json` records
the calculated PORT_ONLY scope. Attempt2's omitted generation checks and
nonaccepted status are documented in `attempt2/interpretation.md`.


## Audit of the carried total (Iteration1880)

Each published total is now re-addable: after the `carried total:` line the readout lists one
`contribution: kind=<k> reference=<r> amount=<n> units=<u>` line per owned record, in the owner's order, and the
shares come from `inventory.carried_weights` — the very list `inventory.carried_weight` sums, so the total and
its parts cannot drift apart. On the authored reward route that is `812 units=0` (the money) and
`532 units=20` (the sword), summing to the printed 20. A record whose weight source is missing or corrupt still
refuses the whole block, so neither a partial total nor a partial share list is published.

## Carried total in the placed terminal (Iteration1875)

The ordinary `inventory` readout now publishes the live owner's carried total in the native 0.1 kg unit: after the authored commander reward it lists the money and the sword and prints `carried total: 20 native units (2 kg)`, because reference 532's packaged stat tail carries 20 units while the money resolves to zero. The block is prepared before publication, so a missing or corrupt weight source refuses the whole readout instead of printing rows with no total, and an absent owner stays explicitly unavailable rather than zero. The rewarded record `items\data\532.itm` is pinned by digest in `_SUPPORTED_WEIGHT_SOURCE_SHA256`. No capacity denominator is introduced.
