<!-- re-reports {"cycle_id":"RE-C029","revision":4,"review_baseline":1021,"N":3} -->

# Active autonomous RE iteration reports

RE-C029 r4, G6, original baseline1014, review baseline1021, N3 new starts;
**0/3 new-interval starts; 7/10 total cycle starts**,1015–1021 retained once.
R3 is exhausted3/3 (1019 research-only;1020 PARTIAL;1021 PARTIAL), with no
production/consumer behavior added. Review: `reviews/review-RE-C029-r3.md`.
Decision `revise_approach`, option(a): actual party-spawn/body producer and
minimum required appearance inputs, one bounded startup-window discrimination,
existing-caller integration and independent scale1/2 native-identity/idle/walk
acceptance. Wear.pak is an unexamined lead, not an established solution.
Current runnable appearance stays the explicit chain-resolved fail-closed
PORT_ONLY Siger stand-in, **not a proven native-runtime binding**.

1021 validates exception plumbing with3277 retained2E1FC liveness hits and both
WOW64 breakpoint/rearm codes; both appearance sites stayed silent during the
armed new-game/library load. Startup preload remains unresolved. This corrects
1020's exclusion based on an unexercised exception path, not the static chain.
Final newgame drive_ok=true; CONTROL_NOT_PASSED refers to person-id controls,
not failed liveness. Raw “both sites fired” and product1021's stale failed-drive/
input prose are superseded by raw counters/decisive capture as reviewed.

**Outcome corrections retained:**1015 and1020 ledger `completed` values are
recording artefacts read as PARTIAL. All1015–1021 canonical start/report/body/
hash entries below remain verbatim, including historical errors qualified by
review.1015's two teardown TclErrors remain separate from acceptance errors.
R3 snapshots were byte/hash verified under `reviews/archive/RE-C029/` before
this metadata-only revision; `revision3-closure.json` says cycle_closed:false.
Ready revision receipt: `reviews/transitions/RE-C029-r3-to-r4.json`.
Default verifies/applies verify-revision/revise with factual STATE alignment.
No report reset, cycle close, successor, closed-cycle activation or reporter.
Only three starts remain to hard maximum10; no extension/rename past it.

RE-C028 genuinely completed1013–1014, final r1, **two unique starts and two
completed reports**, final interval2/3. Its final plan and CURRENT active reports,
including both canonical starts/report bodies and all original historical prose,
were archived verbatim and byte/hash checked before this reset:
`reviews/archive/RE-C028/task-plan-r1.md`, `iteration-reports.md`, `closure.json`.
Before-global/user snapshots and r1/r2 inspection records remain preserved.
Earlier r1 review/disposition is immutable; it is not a separate cycle closure.

Delivered: coordinated movement producer/caller repair and composed scale1/2
real-consumer acceptance. The retained return settles without killing movement
callbacks; subsequent movement, real follow/current-camera, manual pan, modal/HUD
exclusion, active rejection and scheduled display/idle remain usable.
Native NE/north oracles are preserved; south-return/follow-up floats, camera
policy and exemplar presentation remain PORT_ONLY. Fixed captured occupancy
and admitted world identity do not become natural admission or native animation.
Iteration1014 changed no production code. Its scale1 teardown TclError remains
explicitly captured, not silently counted as clean acceptance.

Review: `reviews/review-RE-C028-r2.md`; ready receipt:
`reviews/transitions/RE-C028.json`. Default must verify/activate, align STATE's
high-water1014 and sole NEXT, then dispatch exactly one closed-C028 results
reporter and await verified acknowledgement before C029 substantive work.
No activation, reporting completion, RE start, native launch or STOP change is
claimed by this reset. Pending/ack status remains the live workflow authority.

Append canonical start/report markers below through `tools/re_workflow.py`.

<!-- re-start {"iteration": 1015, "iteration_id": "Iteration1015", "cycle_id": "RE-C029", "started_utc": "2026-10-20T06:20:58.600617+00:00"} -->

<!-- re-report {"iteration": 1015, "iteration_id": "Iteration1015", "cycle_id": "RE-C029", "outcome": "completed", "body_sha256": "d6ccf0ff5def6974ee77f96b7583bd317c2c7771bdd33ffe42b4a9e53c256ee5"} -->
# Iteration1015 — RE-C029 r1 — explicit native-chain appearance binding

**Cycle**: RE-C029 revision 1 (G6, N=4, review baseline 1014) — 1 of 4 interval starts consumed.
**Outcome**: DELIVERED_PENDING_REVIEW. Production code changed; the RL_5 consumer was exercised at
scales 1 and 2, a wrong binding was ablated, and the old code was executed to show the observing
probes fail on it.

## What the iteration set out to do

Replace the RL_5 controlled entity's arbitrary `l0.p1035_siger` resource-name association with an
exact, native-backed selected-entity → appearance-resource binding, consumed by the actual RL_5
viewer, with wrong-binding discrimination, scale1/2 evidence, and every unsupported
animation/anchor/equipment detail left explicitly `PORT_ONLY`/`UNKNOWN`.

## What was recovered

**1. The native appearance producer (PROVEN_STATIC, independently re-derived).**
The CLIENT resolves every actor's appearance through one chain:

```
person id -> scripts\persons\<person_id>.scr  ->  the script's `res_name:` key
          -> persons\<res_name>\<res_name>.pad  +  persons\<res_name>\animation\<state>.csx
```

Iteration1015 decoded the client's path templates, the `res_name:` key and the two-hop call chain
again in `Client.dll` (the project's disposable runtime copy) and matched the retained prior art
entry for entry (`STATIC__CLIENT_ANIM_LOADER_AT_0x1207D894__USES_RETRY_LOADER`,
`STATIC__LOADER_TAIL_BINDS_ANIMS_BY_INDEX__0x1207DB14`,
`STATIC__CLIENT_PERSON_LOADER__FIXED_ANIMS_PLUS_HITS0_3`). Nothing new is claimed for those
addresses; the prior art is the source and the re-derivation is the cross-check.

**Correction carried into this iteration (not a new claim).** The client binds only `tb_stay`
(index 4) and `tb_fun` (index 8) plus `hits0..hits3` at LOAD time. The server's 16-way state table
(`0x1408F280`) selects `tb_stay` vs `tb_go` BY STATE at runtime, so `tb_go` is the walk state and
`tb_fun` is a third behaviour state whose role stays UNKNOWN. The port's `tb_go` choice for movers
therefore stands unchanged, and `tb_fun` was **not** relabelled as walking.

**2. The person-id → family join (PROVEN_STATIC, packaged `scripts.pak`).**
All 782 packaged `scripts\persons\*.scr` members were scanned for the `res_name:` key. Exactly
TWO person ids resolve to the family `L0.P1035_Siger`:
`scripts\persons\l0.p142_siger.scr` and `scripts\persons\l0.p898_victor.scr`. The family is a real
shipped resource reached through the native chain — not a free-floating name. No packaged person
script names the party (`hero*` does not exist), so the controlled actor has **no** person id and
**no** native appearance resource through this chain.

**3. The level's own entity → person-id list (PROVEN_STATIC, packaged save).**
The save's per-level `L1_3` record carries a `BT_ENTS` chunk whose entity records name the level's
persons natively: `L0.P741_priest1`, `L1_2.P382_Weaponary_Leader`, `L1_3.P1_Kotar`,
`L0.P744_oficer1`, `L1.P618_Svet_1Zav`, `L1_2.P134_Svetlograd_Guardian`, plus the `L1_3_T*`
trigger and door records. The controlled party member is not among them.

**4. The `.pad` candidate anchor fields (values PROVEN_STATIC, semantics UNVERIFIED).**
Each `.pad` action record carries two u32 values at `+24`/`+28` that scale with the frame size
(`tb_stay` `(31,74)` on a 59x86 frame, `tb_go` `(41,78)` on 67x93, `rt_go` `(29,75)` on 57x90) and,
for the movement actions, floats at `+32`/`+36` (6.0, 5.0). The client code consuming them was not
decoded, so the port's feet anchor stays `PORT_ONLY` and the candidate is recorded, not used.

## What was integrated

`replay/entity_presentation.py` no longer associates a family with the controlled entity:

* `AppearanceBinding` — a frozen record of `(person_id, res_name, idle_state, walk_state,
  classification, note)`.
* `resolve_appearance_binding()` — walks the native chain and verifies **every** step, returning
  the exact package members with their byte sizes and SHA-256 digests.
* `EntityPresentation` now **requires** a binding and refuses a bare resource name; `load()`
  resolves the chain **before** any sheet is decoded, so a rejected binding never reaches the
  display.
* The global constant `EXEMPLAR_RES_NAME` is gone. The controlled actor's binding is published as
  `CONTROLLED_ACTOR_BINDING`, a clearly distinct **PORT_ONLY** admission.
* `replay/input_play.py` builds that binding explicitly and passes both archives.

Fail-closed cases (all covered by observing tests): absent archives, absent person script, missing
`res_name:` key, **chain mismatch**, absent `.pad`, absent animation sheet, a state with no `.pad`
action record, and sheet geometry disagreeing with its `.pad` record.

## The honest limit — the plan's criterion is NOT met on resource identity

The plan asked for an exact **native-backed controlled-actor** appearance resource. On the recovered
facts that does not exist: the native party body is engine-built, no packaged person script names
the party, and the level's entity list holds only level persons. The controlled actor therefore has
no native appearance resource, and the family remains an **explicit PORT_ONLY admission** — now
chain-resolved, provenance-carrying and fail-closed instead of a bare constant. This is recorded as
a remaining limit, not claimed as achieved. The next review must either accept this reading or
re-plan the cycle onto the party-spawn / `wear.pak` base-body route.

## Verification

**Observing regressions** — `tests/test_entity_presentation.py`, 11 → 17 tests, all OK. Six are new:
the producer refuses a bare resource name; the binding resolves through the native chain (exact
member paths and digests); a mismatched binding is rejected; an absent person id is rejected; a
state without a `.pad` record is rejected; the producer publishes its binding provenance.

**Red/green execution log** (`runs/iteration1015-appearance-binding/red-green-log.json`): the
pre-change module is extracted from git HEAD into a scratch directory and loaded under its own
module name, and the SAME probes run against both versions.

| phase | bare name refused | mismatch refused | chain resolves | all hold |
|---|---|---|---|---|
| GREEN (current) | yes | yes | yes | yes |
| RED (pre-change, git HEAD) | **no** | **no** | **no** | **no** |
| GREEN-again | yes | yes | yes | yes |

**Real Tk consumer** (`runs/iteration1015-appearance-binding/viewer_verify.py`), fresh sessions at
both scales with the admitted `iteration1006-northeast-detour-command` world input and a real
ground click through the real `Label <Button-1>` bind on the supported north-extension cell
`(76,68)`:

| check | scale 1 | scale 2 |
|---|---|---|
| clean exit / errors | true / 0 | true / 0 |
| binding agrees with independent archive reads | yes | yes |
| idle window | 20 samples, `tb_stay`, 12 distinct frames | 20 samples, `tb_stay`, 12 distinct frames |
| idle display reconstruction mismatches | 0 / 20 | 0 / 20 |
| idle bound-member mismatches | 0 / 20 | 0 / 20 |
| walk window | 12 samples (11 moving), `tb_go`+`tb_stay`, 6 distinct cells | 21 samples (20 moving), `tb_go`+`tb_stay`, 7 distinct cells |
| walk display reconstruction mismatches | 0 / 12 | 0 / 21 |
| walk bound-member mismatches | 0 / 12 | 0 / 21 |

**Independence of the identity evidence**: the harness re-reads the person script with its own
regex, re-reads the `.pad` and both animation members from the archives, and decodes the **bound**
member itself to crop the cell the producer selected. Every fed frame is compared pixel-by-pixel
with that independent crop. The producer's own `describe()`/`frame()` output is never the identity
evidence.

**Wrong-binding ablation** (`--run-tag ablation-wrong-binding`, its own directory so it cannot
overwrite the acceptance artifact): a binding whose chain resolves to another family is refused at
viewer start —

```
binding mismatch: person 'l0.p142_siger' resolves to res_name 'L0.P1035_Siger'
but the binding declares 'l0.p1045_bandits_male03'
```

— `viewer_started:false`, nothing drawn.

**Suite**: `python -m unittest tests.test_entity_presentation` → 17 tests, OK. The full discovery
run reports 4 errors, all pre-existing and unrelated
(`test_cscript_dialogue_subset`, `test_kotar_reply_focus_preflight` — the latter fails on the
unrelated dirty `automation/lifecycle.py` pin).

## Bound package members

| role | member | bytes | sha256 |
|---|---|---|---|
| script | `scripts\persons\l0.p142_siger.scr` | — | `26833196f979ea7ba576604a524c6ac09c6583dde5467ef4b83c24666c2e2b33` |
| pad | `persons\l0.p1035_siger\l0.p1035_siger.pad` | 18072 | `157ac17169fd0761a47c9fe977550f97e62b03022af9b32ce2cd140f8d2151d1` |
| idle | `persons\l0.p1035_siger\animation\tb_stay.csx` | 126787 | `583a18491dc9ea25a4818135278ff0d9d624ac7dc88ef18d1fa23879de7eeb1a` |
| walk | `persons\l0.p1035_siger\animation\tb_go.csx` | 223947 | `7937d70a2b57ebfa065b74e0a005cacebd93e7911ab7b75c87d6803c66f5e41f` |

## No native runtime

No GoldenLand/DXWnd process, debugger or instrumentation was launched. The native side of this
iteration is static binary decoding plus packaged archive/save content; the consumer side is the
project's own Tk RL_5 viewer.

## Artifacts

* `evidence/product-iteration-1015.json`
* `runs/iteration1015-appearance-binding/viewer_verify.py` (harness) and its two scale runs
* `runs/iteration1015-appearance-binding/red_green_log.py` + `red-green-log.json`
* `runs/iteration1015-appearance-binding/ablation-wrong-binding/`
* `replay/README.md` — the Iteration1015 paragraph
<!-- /re-report -->

<!-- re-start {"iteration": 1016, "iteration_id": "Iteration1016", "cycle_id": "RE-C029", "started_utc": "2026-10-20T06:55:57.024917+00:00"} -->

<!-- re-report {"iteration": 1016, "iteration_id": "Iteration1016", "cycle_id": "RE-C029", "outcome": "research-only", "body_sha256": "63e0d0194ab281aaf92292fd378c37b221bb6910c2817494eb9ca55c3ffefba2"} -->
# Iteration1016 — RE-C029 r2 — the client's person-appearance instantiation path

**Cycle**: RE-C029 revision 2 (G6, N=3 new starts, review baseline 1015) — 2 of 3 r2 starts consumed.
**Outcome**: research-only milestone. No production code changed, no native runtime launched.
**Why**: the r1 review re-planned the cycle onto the party-spawn/appearance caller. This iteration follows
that caller and recovers how the client actually selects an actor's appearance.

## What was recovered (PROVEN_STATIC)

All addresses are in the project's disposable runtime copy of `Client.dll`, image base `0x12000000`. The
section map was **verified from the PE section table** (`.text` VA `0x12001000` rptr `0x1000`; `.data1`
VA `0x12122000` rptr `0x107000`) rather than assumed, and that map reproduces the retained prior art's
loader string VAs exactly (`scripts\persons\%s.scr` at `0x12129968`, `res_name:` at `0x12129980`,
`persons\%s\%s.pad` at `0x1212998C`, `tb_stay` at `0x121299A0`).

The recovered path, in execution order:

1. **Type dispatch.** A person object is instantiated by TYPE. The dispatcher at `0x1207ECF7` compares
   the type value and calls `0x1207F114` (type 0), `0x1207F260` (type 1), `0x1207ED40` (type 2),
   `0x1207EE0C` (type 4) or `0x1207EFE8` (the default path).
2. **Candidate selection by index.** Every one of those paths selects an APPEARANCE CANDIDATE by INDEX
   from the person object's own candidate list at `+0x440`, through the list walker `0x120822E4`
   (`mov eax,[ecx+4]` head; `mov eax,[eax+0x28]` next; returns the N-th node or `-1`). The index argument
   is caller-supplied: the default path at `0x1207ED37` pushes `0` (the FIRST candidate); the other call
   site `0x12080DAE` pushes a computed value.
3. **Index → person-id string.** The chosen candidate index is stored in the person object at `+0x43C`
   (`0x1207F2DF`–`0x1207F2EA`) and is CONVERTED TO THE PERSON-ID STRING by a service call:
   `mov ecx,[0x12110BCC]; mov edx,[ecx]; push 0x104; push buf; push esi; call [edx+0x28]`
   (`0x1207F01B`–`0x1207F02D`).
4. **String → appearance.** That string is the input to the appearance resolver `0x1207D894` (called at
   `0x1207F036`): it becomes `scripts\persons\<id>.scr` → `res_name:` →
   `persons\<res_name>\<res_name>.pad` + `persons\<res_name>\animation\<state>.csx`.
5. **Result application.** The resolver's output sets the person object's frame geometry/anchor fields
   (`+0x44`/`+0x48` halved into `+0x1C0`/`+0x1C4`, `0x1207F03B`–`0x1207F06C`), the chosen candidate at
   `+0x38` (`0x1207F072`), and the animation/state list at `+0x70C` through `0x1207DF0C`. That list is
   initialised with the constants `0x1CC`, `0x1D1`, `0x22D` and `0x6E` via the list helpers
   `0x12082B78` / `0x12083124` / `0x12082B40`.

## Why this changes the r2 route

The controlled party actor's appearance is **not** chosen by a packed resource name. It is chosen by an
INDEX into that actor's own candidate list, and the index is turned into a person id by a service string
table. So any native-backed party appearance must be recovered as the **candidate list content plus the
index selection** — not as a `res_name`, and not through the packaged NPC script join that the r1 review
found inapplicable.

## What stays UNKNOWN (stated plainly)

* The **population site of the `+0x440` candidate list is not located.** All five `.text` accesses to
  that field (`0x1207ED5D`, `0x1207EE5A`, `0x1207F005`, `0x1207F132`, `0x1207F27E`) are READS that call
  the walker `0x120822E4`, and a byte-level scan for a direct 32-bit write of the form
  `mov dword ptr [reg+0x440], ...` in `.text` returns **zero** sites — the list is therefore filled by a
  constructor/helper path that is not yet decoded. Until then the party actor's candidate CONTENT and the
  selected index stay UNKNOWN.
* The **index → person-id service table** (the object at `0x12110BCC`, vtable slot `+0x28`) is not
  decoded, so the mapping from a candidate index to a concrete person id is not enumerable yet.
* **`cl_skinname`** (console variable; default value `Hero` at VA `0x121225D8`, name at `0x121225CC`) has
  exactly ONE push xref in the client — its registration at `0x120023D1` — and no read site was found. It
  is therefore **not** a proven party-identity source; the literal `Hero` in the client is that variable's
  default, not a person id.
* The **party body is still not located as a shipped resource**: no packaged person script names the
  party, and the party is not an entry of the `L1_3` `BT_ENTS` entity list. The exact party
  body/component inputs remain UNKNOWN, exactly as the r1 review required.
* **`wear.pak` was not examined** in this iteration and remains an unproven lead.

## What is NOT claimed

No native party appearance resource. No native actor view comparison. No production or consumer
behaviour change. The finding is the INPUT the next iteration needs.

## Verification

No production code changed, so no new observing regression applies: `tests/test_entity_presentation.py`
(17 tests) is unchanged and still passes. The evidence validator reports 1354 files, 0 failures. The
disposable runtime was read only; no native process was launched and no scratch directory was left behind.

## Artifacts

* `evidence/product-iteration-1016.json`
* `AUTONOMOUS_RE_STATE.md` — the Iteration1016 bullet and the single Current NEXT
<!-- /re-report -->

<!-- re-start {"iteration": 1017, "iteration_id": "Iteration1017", "cycle_id": "RE-C029", "started_utc": "2026-10-20T07:02:46.148248+00:00"} -->

<!-- re-report {"iteration": 1017, "iteration_id": "Iteration1017", "cycle_id": "RE-C029", "outcome": "research-only", "body_sha256": "e807df58492af2d89b32f8e8c40d8fde1378bec25986739f32dbeaeac969110a"} -->
# Iteration1017 — RE-C029 r2 — the candidate-list population site, and the identity link that is service-side

**Cycle**: RE-C029 revision 2 (G6, N=3 new starts, review baseline 1015) — 2 of 3 r2 new-interval starts consumed.
**Outcome**: research-only milestone. No production code changed, no native runtime launched.
**Why**: Iteration1016 recovered the client's person-appearance instantiation path but left the candidate list's
population site unlocated. This iteration locates it — and finds that the controlled actor's appearance identity is
**service-side**, which is why no packaged name could ever supply it.

## Recovered (PROVEN_STATIC)

**The population site is located — 0x1207F5CB** (plus the sibling at ~0x1207FE0x). The function:

* takes the person object (`mov ecx,[esp+0x3680]` → `ebp`),
* takes the candidate list itself (`lea esi,[ebp+0x440]`), initialises it (`call 0x12082B78`, then
  `push 0; call 0x12083124`),
* builds it **only when the actor has no cached candidate index** (`mov eax,[ebp+0x43c]; cmp eax,-1;
  jne 0x1207F997` — the `-1` case falls through into the build),
* and sets the actor's animation/state constants (`+0x4E0=0x4B`, `+0x4E4=0x6E`, `+0x44C=0x118`,
  `+0x448=0x22D`).

This **supersedes** Iteration1016's statement that the population site was not located.

**The candidate content is built from the actor's own RESOURCE KEY:**

```
mov esi, [ebp + 0x3f4]        ; the actor's key table
mov esi, [esi + ebx*4]        ; one key
mov ecx, [0x12110bbc]         ; the service
call [edi + 0x28]             ; key -> RECORD
lea  edx, [esp + 0x152c]      ; the record lands here
push [edx + 0x14] / +0x18 / +0x1c      (also +0x34/+0x38/+0x3c)
push '%02u.%02u.%04u'         ; 0x12129A74
call 0x120e692a               ; -> the generated id
push edx; mov ecx, [person]; call 0x12082664   ; insert into the candidate list
```

Two field groups are read (+0x14/+0x18/+0x1C at site 0x1207FC0F, +0x34/+0x38/+0x3C at 0x1207FD54),
with the sibling pair 0x120800CD / 0x12080214 repeating both. A second, **named** id idiom exists in the
same subsystem: `sprintf(buf, "%s %s", a, b)` at seven sites (0x1207E8DD … 0x1207ECCB), fed from an
indexed table whose entries are `-1` when absent.

**The decisive negative.** No packaged member in **any** pak has the generated numeric shape:
persons.pak (5212 members), levels.pak (10111), wear.pak (6830), engineres.pak (1041), items.pak (3786)
and scripts.pak (4485) were each scanned for a `\d+\.\d+\.\d+` component — **zero hits** each — and the
782 packaged `scripts\persons\*.scr` likewise. A generated candidate is therefore **not a file name**:
it is a **runtime spawn identifier** that the service translates into the person-id string the resolver
turns into `scripts\persons\<id>.scr`.

So the controlled actor's appearance identity lives in the **service's key → person-id translation**, not
in any packaged name. That is why the packaged-person-script route (782 scripts, no party entry) could
never supply it, and why every name probe came up empty.

## Correction to Iteration1016

The reading that the client distinguishes a good (party) person from an evil one **at the
resource-resolution step**, taken from the strings `persons good: ` / `persons evil: `, is
**withdrawn**. The retained client string inventory (`evidence/pe-inventory.json`) shows the full
format `persons good: \t%d\n` immediately beside the global-map/crime subsystem strings
(`no_way_zone`, `region`, `crime_zone`, `sub_loc`, `[CRIME_LEVEL]`, `scripts\globalmap\soundmap\gmsound.dsc`),
and the xref site is a role-indexed table formatting names for **console output**. They are debug
listing prefixes, not a resource-resolution role flag — consistent with the retained prior art's scoped
negative "no role flag in any of 782 scripts". The correction is recorded in
`evidence/product-iteration-1016.json` under `corrections`, and in STATE.

## What stays UNKNOWN

* The **service's key → person-id translation table** (the objects at 0x12110BBC and 0x12110BCC, vtable
  slot `+0x28`) is not decoded. The controlled actor's generated id, its person id and its exact package
  members therefore remain UNKNOWN.
* Whether the party actor is created through the **generated** path or the **named** `%s %s` path is not
  yet determined. The retained capture's controlled-actor **resource key 0x8612520D** (2249347597) — with
  a high bit set, unlike the plain NPC keys 69 and 126 — is the input whose translation is missing.
* No native actor view comparison is claimed; the controlled actor's appearance is still not a recovered
  resource.
* `wear.pak` remains unexamined and unproven; the direction→row bucket, the per-frame pacing reading and
  the feet anchor remain `PORT_ONLY`.

## Verification

No production code changed, so no new observing regression applies: `tests/test_entity_presentation.py`
(17 tests) is unchanged and still passes. The evidence validator reports 1355 files, 0 failures. The
disposable runtime was read only; no native process was launched and no scratch directory was left behind.

## Artifacts

* `evidence/product-iteration-1017.json`
* `evidence/product-iteration-1016.json` — the two corrections (role words withdrawn; population site
  superseded)
* `AUTONOMOUS_RE_STATE.md` — the Iteration1017 bullet and the single Current NEXT
<!-- /re-report -->

<!-- re-start {"iteration": 1018, "iteration_id": "Iteration1018", "cycle_id": "RE-C029", "started_utc": "2026-10-20T07:08:13.333606+00:00"} -->

<!-- re-report {"iteration": 1018, "iteration_id": "Iteration1018", "cycle_id": "RE-C029", "outcome": "research-only", "body_sha256": "6e9255f82fb36986c574440af7d28e7368eb57d12c7c5ad4df9fa5b4209c5c21"} -->
# Iteration1018 — RE-C029 r2 — the key→person-id translation is host-provided

**Cycle**: RE-C029 revision 2 (G6, N=3 new starts, review baseline 1015) — **3 of 3 r2 new-interval starts consumed**;
the r2 review falls due at the end of this interval.
**Outcome**: research-only milestone. No production code changed, no native runtime launched.
**Why**: Iteration1017 located the candidate-list population site and showed the generated ids *are* the appearance
candidates. The one remaining link was the service that turns a resource key into the person id. This iteration
follows that link to its source.

## Recovered (PROVEN_STATIC)

**The appearance and record services are HOST-PROVIDED engine interfaces, not client-side tables.**

The client's service-registration function is at **0x120CA88C**. It:

* takes the **engine interface aggregate** as an argument and stores it in the global `0x121112F0`
  (`mov edi,[esp+0xc]; mov dword ptr [0x121112f0], edi` — 0x120CA890 / 0x120CA898);
* builds **its own** client-side vtable in the third argument (`mov dword ptr [ebx], eax` …
  `mov dword ptr [ebx+0x54], 0x12098FEC`; the entries are client addresses `0x120C9CC0`,
  `0x120CA0D0`, `0x120CA210`, `0x120CA75C`, `0x120CBD3C`, `0x120CBD54`, `0x120CA724`, `0x120CBD18`,
  `0x120CBCF4`, `0x120CBCC8`, `0x120CBF8C`, `0x120CC188`, `0x120CBCBC`, `0x120C9C14`, `0x12098FEC`);
* then **copies the engine's interfaces out of the aggregate**:

| engine slot | client global | role |
|---|---|---|
| `[edx+4]` | `0x12110F38` | the pak/retry-loader service |
| `[edx+0x8c]` | `0x12110F4C` | the list service the candidate insert uses |
| `[edx+0x34]` | `0x12110BCC` | the **id→string** service the appearance path uses |
| `[edx+0x44]` | `0x12110BBC` | the **key→record** service the population path uses |

with `mov edx, dword ptr [0x121112f0]` at 0x120CA8DF preceding the copies.

**Consequence.** The vtable behind the appearance services — and therefore the **key→person-id translation
table** — lives in the **host module**, not in the unpacked `Client.dll`. The retained prior art already records
that the exe is packed (`STATIC__EXE_PACKED__STATIC_XREF_FROM_FILE_INVALID`), so a static xref into it is
unavailable as well.

## What this closes

The static route from the controlled actor to its appearance **resource** is exhausted in the client. The
client-side chain is now fully mapped end to end:

```
actor's key table (+0x3F4)
  -> key->record service 0x12110BBC (host)
  -> record's three numeric fields (+0x14/+0x18/+0x1C, +0x34/+0x38/+0x3C)
  -> generated id  '%02u.%02u.%04u'
  -> candidate list  +0x440   (population site 0x1207F5CB, insert 0x12082664)
  -> selected candidate (index cached at +0x43C)
  -> id->string service 0x12110BCC (host)
  -> resolver 0x1207D894  ->  scripts\persons\<id>.scr -> res_name -> pad + animation sheets
```

and the **one remaining value** is the person id string the host service returns for the controlled actor's
**resource key 2249347597 (0x8612520D)** — retained in `runs/iteration1006-nonsouthwest-arrival/samples.json`.
From it the chain yields the family and the exact package members
(`persons\<res>\<res>.pad`, `persons\<res>\animation\*.csx`).

**Its two sources:** (a) a bounded **native observation** of exactly that one call — the r2 plan's own escape
clause, "a bounded attributable native observation for exactly one precise missing value"; and (b) the host's
own data table, reachable only through the packed module or the running game.

## The carried negative (unchanged, and bounded)

No packaged member in any pak has the generated numeric shape — persons.pak (5212 members), levels.pak (10111),
wear.pak (6830), engineres.pak (1041), items.pak (3786), scripts.pak (4485) — and the 782 packaged
`scripts\persons\*.scr` likewise; and no plausible key-byte decomposition of `0x8612520D`
(`134.18.21005`, `134.18.0082`, `06.18.21005`, `06.18.0082`, `18.82.3462`) matches a packaged member. This is a
**bounded negative**, not a proof of absence: the real generated id comes from the service *record*'s fields,
which are not derivable from the key offline.

## Not claimed

No native party appearance resource. No native actor view comparison. No production or consumer behaviour
change. The controlled actor's association with any specific packaged family remains **UNPROVEN**.

## Verification

No production code changed, so no new observing regression applies: `tests/test_entity_presentation.py`
(17 tests) is unchanged and still passes. The evidence validator reports 1356 files, 0 failures. The disposable
runtime was read only; no native process was launched and no scratch directory was left behind.

## Artifacts

* `evidence/product-iteration-1018.json`
* `AUTONOMOUS_RE_STATE.md` — the Iteration1018 bullet and the single Current NEXT (the r2 review falls due)
<!-- /re-report -->

<!-- re-start {"iteration": 1019, "iteration_id": "Iteration1019", "cycle_id": "RE-C029", "started_utc": "2026-10-20T07:20:28.064919+00:00"} -->

<!-- re-report {"iteration": 1019, "iteration_id": "Iteration1019", "cycle_id": "RE-C029", "outcome": "research-only", "body_sha256": "51a3b867c034f12b80c2af5bb39e798dbb5102030951411a81b946140035e7b5"} -->
# Iteration1019 — RE-C029 r3 — the bounded native observation, prepared and validated

**Cycle**: RE-C029 revision 3 (G6, N=3 new starts, review baseline 1018) — 1 of 3 r3 new-interval starts consumed.
**Outcome**: research-only milestone. **No production code changed, no native process was launched, nothing was
attached and no code was patched.** The observation is built and statically validated; the bounded gated run is the
next start.

## Why this iteration stopped at preparation

The r2 review selected option (a): a **bounded native observation of exactly one missing value** — the person id
the host engine service returns for the controlled actor's resource key `2249347597` (`0x8612520D`) — followed by
the same native-identity integration and actual scale1/2 consumer acceptance.

A native run in this project is not a single command: it carries the preflight, the disposable reset, the
screenshot gate and its per-run confirmation file, move-then-hold input, the run itself, and a verified cleanup
(INT3 byte restored with a readback assert, `DebugActiveProcessStop`, no owned orphan process, disposable tree
reset, unchanged authoritative input integrity). That is a full milestone in its own right, and it deserves its
own start with a clean preflight rather than being appended to a turn that had already delivered three iterations
and two review cycles. The value of this iteration is that the run is now **mechanical**: the address, the
argument layout, the ASLR status and the positive control are all settled and checked.

## The probe (built, validated, NOT yet executed)

`tools/_native_client_person_id_probe.py` — an INT3 probe at the client's resolver call site.

**The site** — `0x1207F036` (RVA `0x7F036`, file offset `0x7F036` in the disposable client), bytes
`e8 59 e8 ff ff` = `call 0x1207D894`. That is the **only** call site of the appearance resolver, and the id
string it consumes is the host service's output.

**The argument layout at the hit** — exact:

```
0x1207F021  lea  eax, [esp]        ; the id buffer
0x1207F024  push 0x104             ; size
0x1207F02B  push eax              ; buffer
0x1207F02C  push esi              ; the selected candidate
0x1207F02D  call [edx + 0x28]      ; HOST SERVICE -> fills the buffer
0x1207F030  lea  edx, [esp]        ; edx = the buffer
0x1207F033  push edx              ; the id string argument
0x1207F034  mov  ecx, edi
0x1207F036  call 0x1207D894        ; <-- PROBE SITE
```

So on an INT3 hit the id is **already in the buffer**, and the buffer pointer is the top of the stack: one dword
read at `[ESP]` plus one `0x104`-byte read yields the person id. The hit also yields `edi` = the person object,
whose cached candidate index is at `+0x43C` and whose key-table pointer is at `+0x3F4` — the attribution inputs.

**The ASLR check.** `Client.dll`'s `DllCharacteristics` is `0x0000`: `DYNAMIC_BASE` is **clear**, so the client
loads at its preferred base `0x12000000` and a fixed-VA patch is valid — the same convention the retained
`tools/_native_weather_breakpoint_probe.py` already uses against this client. The site is inside `.text`, so the
patch is a legal code patch.

**The positive control.** The probe is **not** self-validating: a hit only means "some actor resolved an id".
The control is the six person ids independently known from the save's `L1_3` `BT_ENTS` chunk — `L0.P741_priest1`,
`L1_2.P382_Weaponary_Leader`, `L1_3.P1_Kotar`, `L0.P744_oficer1`, `L1.P618_Svet_1Zav`,
`L1_2.P134_Svetlograd_Guardian`. A run that reports **none** of them did not exercise the site, whatever else it
produced; only after the control passes can an id outside that set be read as a **candidate** party id.

**Reuse.** The INT3 attach/arm/rearm/readback-restore machinery is the retained, proven pattern of
`tools/_native_weather_breakpoint_probe.py`; the launch/drive/sampling/cleanup chain is the retained
`runs/iteration671-slot1move/slot1move.py` runner (pre-launch input snapshot, host check, disposable reset, DXWnd
launch, owned-process identity verification, client module base/size/SHA verification, cleanup with disposable
reset and input-integrity hashes).

**The gates that still apply.** Screenshot gate reviewed and released through a per-run confirmation file under
the ignored `runs/` tree; move-then-hold input; verified cleanup (INT3 byte restored with a readback assert,
`DebugActiveProcessStop`, no owned orphan process, disposable tree reset, unchanged authoritative input integrity).

## Preflight performed (clean)

* `python tools/check_host.py` → `host check: OK`
* `python -m automation.goldenctl inspect` → no owned runtime process alive (`status: no_match`)
* `runtime/disposable/work/game/GoldenLand.exe` and `runtime/disposable/work/dxwnd/dxwnd.exe` present
* no STOP marker; mode `USER_AWAY_RUNTIME_ALLOWED` (standing authorization)

The probe compiles (`py_compile`) and its constants are asserted by import.

## Not claimed

The controlled actor's person id is **not** observed. No native party appearance resource. No native actor view
comparison. No production or consumer behaviour change. The `wear.pak` lead remains unexamined and unproven, and
the direction→row bucket, the per-frame pacing reading and the feet anchor remain `PORT_ONLY`.

## Verification

No production code changed, so no new observing regression applies: `tests/test_entity_presentation.py`
(17 tests) is unchanged and still passes. The evidence validator reports 1357 files, 0 failures. No native
process was launched, so there was nothing to clean up; the read-only preflight left no state behind and no
scratch directory remains.

## Artifacts

* `tools/_native_client_person_id_probe.py` — the validated probe
* `evidence/product-iteration-1019.json`
* `AUTONOMOUS_RE_STATE.md` — the Iteration1019 bullet and the single Current NEXT
<!-- /re-report -->

<!-- re-start {"iteration": 1020, "iteration_id": "Iteration1020", "cycle_id": "RE-C029", "started_utc": "2026-10-20T07:25:45.185422+00:00"} -->

<!-- re-report {"iteration": 1020, "iteration_id": "Iteration1020", "cycle_id": "RE-C029", "outcome": "completed", "body_sha256": "5992ff1755f39523bd8448b42713b69b17121b99192918f4fd52be9643779861"} -->
# Iteration1020 — RE-C029 r3 — the bounded native observation, executed

**Cycle**: RE-C029 revision 3 (G6, N=3 new starts, review baseline 1018) — 2 of 3 r3 new-interval starts consumed.
**Outcome**: the prepared observation was EXECUTED. The result is a **PROVEN_RUNTIME NEGATIVE for the controlled
actor**: the client's person-appearance resolver was never executed in the session, while the drive and the
instrument are both positively controlled. No production code changed.

## What was run

`runs/iteration1020-person-id-capture/run_capture.py` (run-local; it CALLS the project's existing helpers and
edits nothing in `automation/`) launched the disposable slot1 RL_5 game and ran
`tools/_native_client_person_id_probe.py --drive-slot1`, which attaches, arms the client's resolver entry
`0x1207D894` (the MUST-FIRE control) and the id call site `0x1207F036`, drives the retained slot1 load flow and
captures the person ids.

## The positive controls (all pass)

| control | result |
|---|---|
| main-menu renderability gate | passed |
| slot1 **selection** gate | passed — `row0_mean 131.36`, `row1_mean 142.63`, `slot1_highlighted true` |
| the load | activated; the post-load frames show the RL_5 world, the party and the HUD |
| the walk phase | the party moved (figures and minimap marker shifted) |
| client module identity | passed like for like — module row base `0x12000000`, module row `image_size 1441792` (the PE `SizeOfImage`, **not** the on-disk 1331200), module row `file_sha256 fbf213b4…` |
| the probe's own pre-patch module read | `base_matches true`; the runtime targets were computed from the module's **actual** base |
| the INT3 arming | the byte read back as `0xCC` at both sites |
| the debug session | live — 5 CREATE_THREAD, 4 CREATE_PROCESS, 6 LOAD_DLL, 3 UNLOAD_DLL |

## The negative

The probe received **zero exception events of any kind** — the debug event counts were `{2:5, 4:4, 6:6, 7:3}` with
**no code 1 at all**, and the exception-code counter is empty. An armed INT3 that is executed always produces an
exception event, so **neither** the resolver entry `0x1207D894` (the MUST-FIRE control) **nor** the id call site
`0x1207F036` was executed in the session.

**Scope**: the loaded slot1 RL_5 outdoor area, with the party standing and then walking through it. The only
actors present are the two **party** figures (matching the two HUD portraits). The level's `persons.pak`-backed
persons — the six `L1_3` `BT_ENTS` persons: the priest, Kotar, the officer, Svetlograd's men — live in other
cells and were never in range, so the control ids could not be produced.

**What this is not**: it is not a claim that the site is wrong or the instrument blind. The drive, module, arming
and debug-session controls all pass, and a non-executed INT3 is reported as *zero exception events* rather than as
*zero hits at the site*. It is a property of the **actor set** in the loaded area, and it is scoped to that.

## Why it matters

The controlled party actor's appearance is **not** produced through the `persons.pak` person chain. That chain
serves the **level-person** path, and the party is not in it. This is the first **runtime** observation on the
**controlled actor itself** — the retained "engine-built party body" note was a different character in a
different scene, compared *by description* — so it corroborates the r2/r3 finding with runtime evidence on the
actor the cycle is about. It also means the controlled actor's person id **cannot** be recovered through this
chain: the actor is not in it.

## Not claimed

The controlled actor's person id is not recovered. The six known ids were not observed, so the instrument has no
**positive** end-to-end confirmation yet — only the drive, module, arming and debug-session controls. No native
party appearance resource, no attributable native actor view comparison, no production or consumer change.

## The eight attempts, honestly

Each failure was a **harness defect, not a native negative**, and each was fixed against the retained proven
probe `tools/_native_door_registration_probe.py`:

1. `inspect()` called without its exe argument;
2. the client module row read before the DLL was mapped (the project's own `_validate_client` waits for it);
3. the probe's drive missing the repo root on `sys.path`;
4. the debuggee's startup events left uncontinued — the game stayed **suspended** and its window never rendered;
5. the WOW64 exception spellings: the INT3 arrives as `0x4000001F`, not only `0x80000003`;
6. the 64-bit `ExceptionAddress`, whose low 32 bits are the WOW64 target's address;
7. the identity gate comparing the module row's `image_size` against the on-disk file size;
8. the expectation key renamed while the gate still read the old one.

Every attempt's cleanup was verified clean before the next.

## Cleanup (the full retained checklist, all passed)

HKCU restored (no errors) · both owned processes terminated · no owned orphan process · the disposable reset with
its baseline hashes matched and `external_writes` false · the immutable input signatures unchanged for
`authoritative_zlato2`, `authoritative_dxwnd` and `legacy_zlato2` · host check OK.

## Artifacts

`runs/iteration1020-person-id-capture/` — `run-manifest.json`, `probe-result.json`, `runner-console.log` and the
gate frames under `screenshots/` (main-menu, load-menu, slot1-selected, post-load 5/15/30 s, walk 0..2).
`evidence/product-iteration-1020.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1021, "iteration_id": "Iteration1021", "cycle_id": "RE-C029", "started_utc": "2026-10-20T08:09:21.165371+00:00"} -->

<!-- re-report {"iteration": 1021, "iteration_id": "Iteration1021", "cycle_id": "RE-C029", "outcome": "partial", "body_sha256": "9725fe8bdd08ab517d80fca3ab43bacbbb2953e9fbca1a50f602e4a8fcceaebb"} -->
# Iteration1021 — RE-C029 r3 — the instrument validated, and the person chain observed not to run

**Cycle**: RE-C029 revision 3 (G6, N=3 new starts, review baseline 1018) — **3 of 3 r3 new-interval starts
consumed**; the r3 review falls due at the end of this interval.
**Outcome**: a decisive capture. No production code changed.

## The method was changed first

The slot1 route was replaced by the **retained PROVEN_RUNTIME new-game flow**
(`evidence/native-gameplay-reached-20261003.json`): `DRAG@768:147` (the "Играть" entry) → the character
creation screen → `DRAG@847:724` (the confirm check-mark) → **gameplay**.

The captured frame (`screenshots/gameplay-20s.png`) is the **l1_3 upper-floor library room** — stone walls,
bookshelves, benches, a rug, a hanging lamp, the HUD with the party portrait and the 21:21 clock, the open
dialogue *"Верховий Хрен Когар: Доброе утро, Вертас. Слушай меня внимательно"* — and **three visible figures**
(the party member in the blue/white striped top, a grey figure, a red/white figure). The level's
`persons.pak`-backed persons are therefore on screen in this session.

## The instrument is validated

A **MUST-FIRE liveness control** was armed alongside the appearance sites: `0x1202E1FC` — the site the prior art
*proved* fires in a gameplay scene with "character, NPCs, doors and HUD present" against this very client
(`evidence/native-client-2e1fc-validated-20260923.json`: status SUCCESS, HIT ordinal 5, `handler_va
0x1202E1FC`).

It fired **3277 times**, with the WOW64 breakpoint code `0x4000001F` (3277) and its single-step rearm
`0x4000001E` (3276) both present, the address selected from the 64-bit `ExceptionAddress`'s low 32 bits, the
registers read, and the INT3 restored with a readback assert.

**The exception plumbing works.** The earlier zero-exception-event readings were a plumbing artefact of the
un-armed control, not a property of the code path.

## The finding

With the instrument validated, the two appearance sites fired **zero times**: the client's person-appearance
resolver `0x1207D894` (the MUST-FIRE control for the appearance path) and the id call site `0x1207F036` were
**not executed** in a session that reached the l1_3 library room with NPCs on screen.

So the chain the C027/C029 binding is built on —

```
person id -> scripts\persons\<id>.scr -> res_name -> persons\<res>\<res>.pad + animation sheets
```

— is **not** the runtime appearance path for the observed actors. The controlled actor's appearance arrives by
some other route.

**This corrects Iteration1020**, whose zero rested on an unexercised exception path: the negative is a property
of the code path, not of the plumbing. It weakens — without formally excluding — the chain the port's binding is
built on.

**Remaining caveat**: the probe attaches after the client module is mapped, so a resolution in the client's own
**startup** is outside the armed window, and a startup preload reused by the level load would explain the zero.
The new-game *load* itself was armed, so a load-time resolution is excluded; covering the startup window needs
the launch-under-debugger variant.

## Two harness defects found and fixed on the way

1. The drive worker was started only for `--drive-slot1`, so the first new-game run had **no worker** and an
   empty drive result. The corrected runner status derivation reported it as `DRIVE_NOT_REACHED` rather than as a
   completed milestone — the derivation fix earned its keep.
2. The renderability gate saved **no frame** on failure, so a failed gate was undiagnosable. It now saves every
   poll's frame and the last polls' stats.

## Not claimed

No person id was obtained; the six known control ids were never seen at the resolver; no native party appearance
resource and no attributable native actor view comparison.

## Cleanup — the full retained checklist, all passed

HKCU restored · both owned processes terminated · no owned orphan · the disposable reset with its baseline hashes
matched and `external_writes` false · the immutable input signatures unchanged for all three roots · the probe's
own INT3 restore verified with a readback assert. The run was **unmonitored** (the Procmon path needs an operator
UAC confirmation and the operator was away), so the external-effects figure is the reset tool's own census.

## Artifacts

`runs/iteration1020-person-id-capture/newgame/` — `run-manifest.json`, `probe-result.json`, the runner console
log and the gate frames. `evidence/product-iteration-1021.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1022, "iteration_id": "Iteration1022", "cycle_id": "RE-C029", "started_utc": "2026-10-20T08:35:51.911749+00:00"} -->

<!-- re-report {"iteration": 1022, "iteration_id": "Iteration1022", "cycle_id": "RE-C029", "outcome": "partial", "body_sha256": "ffdad5da69c34d28f7f64a5af067dc2ed456afc84c52e31484fb31d05f0ad6f7"} -->
# Iteration1022 — RE-C029 r4 — the preload question, discriminated

**Cycle**: RE-C029 revision 4 (G6, N=3 new starts, review baseline 1021) — 1 of 3 r4 new-interval starts consumed.
**Outcome**: a decisive redirect. No production code changed.

## The startup window could not be armed — and the cause is recorded

The module-load arming was implemented and exercised, but the **client's LOAD_DLL stop is unreachable through
this launch chain**: the game process is created by DXWnd, so the runner only learns the game pid *after* the
client has already been loaded. The run shows it exactly — 19 LOAD_DLL events were seen and every one was a
32-bit **system** dll (`0x61780000`, `0x759e0000`, `0x70000000`, …), while the **client's** load event, the one
at base `0x12000000`, is absent because it happened before the attach.

Covering the startup needs the game created under the debugger (`DEBUG_ONLY_THIS_PROCESS`) or a loader hook —
an instrument change, not a re-run.

## The decisive census

A read-only scan of the target's 32-bit address space for the packaged person ids, taken **twice in the same
session**: before the drive (the level is not loaded) and after it (the l1_3 library room is loaded, its NPCs
on screen).

| | scanned | `persons\` prefix | level person ids |
|---|---|---|---|
| **before the drive** | 10 MB | present at `0x3a00028` | **absent** |
| **after the drive** | 113 MB | `0x3a00028`, `0x421303a`, `0x10439688`, `0x105653a4` | `L0.P741_priest1` at `0x42dd5c0` / `0x1046a8f4` / `0x105a0710` / `0x10e7794c`; `L1_3.P1_Kotar` at `0x40aeb38` / `0x42dbcf8` / `0x1046aca8` / `0x10562de1`; `L0.P744_oficer1` at `0x10579c64` / `0x10b595f4` / `0x10c8e7e8`; `L1.P618_Svet_1Zav` at `0x1046b005` / `0x109eeb0c` / `0x10d64be0` |

The liveness control (`0x1202E1FC`) fired **3205 times** in the same session while the two appearance sites
fired **zero times**.

**Conclusion.** The client does **not** preload the level's person data. The ids enter the client's memory at
**level load**, and they are the **server's** — the same ids the save's `L1_3` `BT_ENTS` chunk carries. The
`scripts\persons\<id>.scr` → `res_name` → `persons\<res>\<res>.pad` + animation sheets chain is **not executed**
while that happens.

So the missing thing is **not** the person id — it is already in the client's memory, and the census
addresses are the join — but the **resource** the delivered id maps to, which is the field the chain would have
resolved into a family. The exemplar family `L0.P1035_Siger` and the `PAD ` header were **not found** anywhere in
the scanned memory, so the port's admitted exemplar is not the running game's resource either.

**A census self-guard was added**: a scan below a 4 MB floor now publishes `inconclusive` instead of an absence
list, so a failed scan can never enter the record as evidence of absence. (An earlier attempt scanned 0 bytes and
would have reported every needle absent — that defect is fixed, and the recorded run is the one whose scan
actually read 10 MB / 113 MB.)

## Not claimed

No person id was captured at the resolver; no native party appearance resource; no attributable native actor
view comparison; and the instrument still has **no positive end-to-end confirmation at the appearance sites** —
the liveness control validates the plumbing, not the appearance path.

## Cleanup — the full retained checklist, all passed

HKCU restored · both owned processes terminated · no owned orphan · the disposable reset with its baseline hashes
matched and `external_writes` false · the immutable input signatures unchanged for all three roots · the probe's
own INT3 restore verified. The run was **unmonitored** (the Procmon path needs an operator UAC confirmation and
the operator was away), so the external-effects figure is the reset tool's own census.

## Artifacts

`runs/iteration1020-person-id-capture/newgame/` — `run-manifest.json`, `probe-result.json`, the runner console
log and the gate frames. `evidence/product-iteration-1022.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1023, "iteration_id": "Iteration1023", "cycle_id": "RE-C029", "started_utc": "2026-10-20T08:59:01.671959+00:00"} -->

<!-- re-report {"iteration": 1023, "iteration_id": "Iteration1023", "cycle_id": "RE-C029", "outcome": "partial", "body_sha256": "e91504c91fb1566354232a6a05e904b397312434ee1f802f482e6df726cd5aa0"} -->
# Iteration1023 — RE-C029 r4 — the delivered record carries no appearance descriptor

**Cycle**: RE-C029 revision 4 (G6, N=3 new starts, review baseline 1021) — 2 of 3 r4 new-interval starts consumed.
**Outcome**: the r4 question is answered. No production code changed.

## What the census addresses turned out to be

The client's **string pool holding the level's SEF text**, not binary records. The dumps show the SEF keys
as adjacent strings — for `L1_3.P1_Kotar`: `name: `, `"L1_3.P1_Kotar"`, `position `, `284 68 `,
`literary_name `, `scr_inv `, `"inv002_rich_spearman"` and the dialogue path
`"l1_1\l1_2.p382_weaponary_leader.d382.age"`. The other neighbourhoods are the same pool: a trigger
(`L1_3_T16_to_open_sklad`), a literary name (`elya`), a sound directory (`sounds\persons\hero\`) and a
shader path (`L0.P1161_High_Priest_Cult_Heroes\steps\stone.ssh`).

**`.ssh` is a shader, not a sprite**: `scripts.pak` holds 2502 `.ssh` members (e.g.
`scripts\shaders\attack\01.ssh`), 1456 of them under a `steps\` subdirectory, and **no other pak holds
one** — so that neighbour is not an appearance descriptor.

## The delivered record carries no appearance

The l1_3 SEF source (`levels\single\l1_3\l1_3.sef`, 6964 bytes) defines each entity with **name** (the
person id), position, literary_name, direction, route_type, route, radius, delay_min, delay_max, tribe,
scr_dialog and scr_inv. The complete key census is: literary_name, cell_00…cell_05, cursor_name,
script_name, is_active, position, direction, cells_name, inv_name, is_visible, route_type, radius,
delay_min, delay_max, tribe, scr_dialog, scr_inv, route, literary_name_open, literary_name_close,
is_transition, is_opened.

**There is no sprite, model, mesh, animation or appearance field anywhere in it.** And the `PAD `
descriptor header was found in **neither** census — before the level load or after it — so the
`persons.pak` data is not in the client at all. Together with 1021/1022 (the chain's resolver never
executes), the `persons.pak` person chain is not the runtime appearance path for the observed actors.

## A positive party lead

The controlled actor **does** have a packaged resource namespace: `sounds\persons\hero\` exists in
`sounds.pak` with **51 members** (the hero's attack sounds: hand, t_axe crushing/distance/hacking/
pricking, …), and the string `sounds\persons\hero\` sits in the client's memory right beside the entity
strings — so the `hero` family is a real packaged namespace, not a placeholder. The level persons have
their own sound families in the same namespace.

## The r4 answer

The delivered entity record carries **no** appearance descriptor, and the `persons.pak` chain is **not
executed**, so the controlled actor's appearance is **built at runtime** rather than resolved from a
delivered id. The `hero` namespace is the concrete lead for what the party actually is, and the
appearance side of that namespace — plus the party-spawn/body producer that builds it — is the next
target.

## Not claimed

No appearance resource recovered; no native party appearance resource; no attributable native actor view
comparison; and the instrument still has **no positive end-to-end confirmation at the appearance sites**
(the liveness control validates the plumbing, not the appearance path). The client's startup window
remains unobserved — the game process is created by DXWnd, so the client's LOAD_DLL stop is unreachable
by attaching.

## Cleanup — the full retained checklist, all passed

HKCU restored · both owned processes terminated · no owned orphan · the disposable reset with its baseline
hashes matched and `external_writes` false · the immutable input signatures unchanged for all three roots ·
the probe's own INT3 restore verified. The run was **unmonitored**.

## Artifacts

`runs/iteration1020-person-id-capture/newgame/` — `run-manifest.json`, `probe-result.json` (census hits
with their addresses, the record dumps with their strings, the liveness hits, the drive steps, the cleanup
checklist) and the gate frames. `evidence/product-iteration-1023.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1024, "iteration_id": "Iteration1024", "cycle_id": "RE-C029", "started_utc": "2026-10-20T09:07:15.663020+00:00"} -->

<!-- re-report {"iteration": 1024, "iteration_id": "Iteration1024", "cycle_id": "RE-C029", "outcome": "partial", "body_sha256": "2b7bcfd10d74f0c8c20927ef704f9acee0943bbaa54fadfa4dbec8098c1c2ed0"} -->
# Iteration1024 — RE-C029 r4 — the controlled actor's appearance resource set, recovered exactly

**Cycle**: RE-C029 revision 4 (G6, N=3 new starts, review baseline 1021) — **3 of 3 r4 starts consumed; this is
the cycle's TENTH and FINAL unique start (10 of 10)**. The r4 review falls due immediately after it and the
cycle must be closed by it.
**Outcome**: the answer. No production code changed and no native runtime was launched — the milestone is a
packaged-content recovery over the retained census.

## The controlled actor is the `hero` resource family

A family spanning namespaces the retained prior art never covered:

| role | members |
|---|---|
| descriptor | `scripts\persons_res\hero.prs` (440 bytes) |
| body/audio descriptors | `scripts\shaders\persons\hero\{die.ssh, suffer.ssh, steps\{grass,ground,sand,snow,stone,water,wood}.ssh}` — 9 members (134/251/435/331/317/315/325/381/425 bytes) |
| sounds | `sounds\persons\hero\*` — 51 members |
| other | `scripts\hero.scr`, `scripts\herowear.scr`, `scripts\inventory\hero_items.inv`, `sdb\hero.sdb` |

The descriptor declares the hero's per-surface shaders and its death/suffer sounds:
`die: "persons\hero\die.ssh"`, `suffer: "persons\hero\suffer.ssh"`, and a `moved` block with `step: 3` and
`step: 9` plus `grass/ground/sand/snow/stone/water/wood: "persons\hero\steps\<surface>.ssh"`. The `.prs`
paths are relative to `scripts\shaders\`.

## What an `.ssh` is

A **shader/audio descriptor, not a sprite**. `steps\ground.ssh` declares min_dist 3, max_dist 200, vol 1.0,
eax_factor 0.8, loop 0, 3d 1 and the four footstep waves
`sounds\persons\footsteps\common\ground\ground_1..4`; `die.ssh` declares the wave `sounds\persons\hero\die`.

## The namespace discovery

`scripts\persons_res\` holds **277** members — `hero.prs` plus 276 per-person `.prs` files — and
`scripts\shaders\persons\<family>\` the matching `.ssh` bodies (9 for `hero`, 26 for the priest's
`l0.p1161_high_priest_cult_heroes1`).

The parallel case is exact, and it is the **positive native-backed join**: the *priest's* descriptor
`scripts\persons_res\l0.p1161_high_priest_cult_heroes.prs` names
`persons\L0.P1161_High_Priest_Cult_Heroes\steps\stone.ssh`, and the **client's own memory** (the
Iteration1023 dumps) held that exact string — so the client reads these per-person `.prs`-derived resources
at runtime.

## The valid wrong-identity discrimination is established

The port's RL_5 controlled-actor stand-in is the `persons.pak` family `l0.p1035_siger` (reached through
`scripts\persons\l0.p142_siger.scr` → res_name `L0.P1035_Siger`), while the controlled actor's own family is
`hero`. **Different families, different namespaces** — and the `persons.pak` chain is not executed for the
observed actors (Iterations 1021/1022). The port's binding is therefore **not** the controlled actor's native
appearance resource.

## What is still not recovered — stated plainly

The **visual sprite** of the controlled actor and the party-spawn body producer: the `.ssh` are audio/shader
descriptors, so the sprite-level body is the engine-built composite (the `.prs`'s `material_armor` /
`material_weapon` plus the wear kit and the inventory). The `.ssh`/material/kit decode is the next piece of
work — it is not smuggled into this start.

Also open: the port still displays the chain-resolved PORT_ONLY Siger stand-in (which is now *known* to be a
different family); the client's startup window remains unobserved (DXWnd launches the game, so the client's
LOAD_DLL stop is unreachable by attaching); and the instrument still has no positive end-to-end confirmation
at the appearance sites.

## Accounting

**10 of 10 unique starts consumed; r4 exhausted 3 of 3.** The r4 review falls due immediately and the cycle
must be closed by it — no further start is possible, and a closed cycle requires ONE fresh
`re-results-reporter` dispatch (Luna/@task) with a verified receipt before any successor cycle is planned.

## Artifacts

`evidence/product-iteration-1024.json`; the retained census and dumps under
`runs/iteration1020-person-id-capture/newgame/`.
<!-- /re-report -->
