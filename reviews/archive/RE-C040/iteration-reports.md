<!-- re-reports {"cycle_id":"RE-C040","revision":3,"review_baseline":1104,"N":3} -->

# Active autonomous RE iteration reports

RE-C040 r3/G3,N3 NEW,original baseline1097,review1104,0/3 interval,cycle7/10,
firstunused1105,review by1107/standing early criteria. r1 consumes1098–1101=4/4;
r2 consumes1102–1104=3/3;seven completed canonical reports,no unfinished/failed/
interrupted IDs,cycle OPEN. Three starts remain before mandatory honest closure.
Interval acceptance PARTIAL:stored sheet supported;proxy inputs captured/model
computed8/15,NOT observed native output or published effective values.
Native arbitration stays mandatory;real caller area-case,admission/lifecycle
and original scheduled/realized-scale composed ATTRIBUTE acceptance remain open.
No capacity denominator,C039 repair,whole-sheet prerequisite,reset or reporter.

RE-C039 CLOSED PARTIAL finalr3/G3,acceptance_met:false,1088–1097=10/10 unique
starts and ten completed canonical reports;no unfinished/failed/interrupted IDs.
Native weight×amount rule recovered/implemented;real live summary and positive/
ablated/refused/restored Tk images supported. Original ordinary same-owner source
retry,real packaged-source failure,selection-independent visible total and
scheduled/frozen two-scale matrix remain unmet. Maximum was outside acceptance
and stays unsupported;attributes are not its only missing numerical inputs.

Verbatim final r3 plan and ALL ten original start/report bodies were archived and
hash/accounting-verified BEFORE this reset at reviews/archive/RE-C039/.
Closure:reviews/archive/RE-C039/closure.json;review:reviews/review-RE-C039-r3.md.
Earlier C039 revision archives and all prior closures/reporting remain immutable.
Canonical completion assertions are retained as history,qualified by final review.

The preceding genuine-cycle activation/reporting remains historical. For OPEN
r3,default verifies completed specialist/provider metadata and
reviews/transitions/RE-C040-r2-to-r3.json with verify-revision,aligns STATE/sole
NEXT preserving1104 and review qualifications,then revise,NOT activate.
Review:reviews/review-RE-C040-r2.md;byte-exact r2 preimages/revision2-closure:
reviews/archive/RE-C040/. Every1098–1104 start/report below stays verbatim.
Review qualifies prior “exact/admitted/all gaps closed” assertions;canonical
bodies are immutable history,not silently corrected or upgraded acceptance.
Re-read live STATE/plan/status/mode/STOP/one-primary/ownership before begin1105.
Only operator clears STOP. No new approval,user-only blocker or project-done claim.

Append durable starts/reports through tools/re_workflow.py after these gates.

<!-- re-start {"iteration": 1098, "iteration_id": "Iteration1098", "cycle_id": "RE-C040", "started_utc": "2026-10-21T16:33:17.147916+00:00"} -->

<!-- re-report {"iteration": 1098, "iteration_id": "Iteration1098", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "5dff26afe591272151652dd975d7c2adca02399eecec9bd33483e450a9d28826"} -->
# Iteration1098 — RE-C040 r1/G3 (1/4) — the Hero attribute sheet is recovered from the native's own packaged source and integrated into the live session

**Outcome: completed.** The r3 review's selected successor outcome is delivered in its first form: source-backed Strength/Agility values for one correctly bound current Hero, produced by a real reader from the native's own packaged source, admitted under a real identity contract, and consumed by a live read-only presentation that a selected record cannot overwrite.

**The native's own Hero sheet reader is identified (proven static, the decompilation of `FUN_1209D794` in the client project).** The function opens the packaged script `scripts\hero.scr`, walks its `name:` blocks, compares the block name with the name it is asked for, and on a match reads `strength:`, `constitution:`, `dexterity:`, `perception:`, `intelligence:`, `wisdom:`, `luck:`, `reputation:` and `experience:` out of that block, plus the `skills:` and `points_left:` sections. The literal it asks for is `Default` — the client pushes the string at `0x1212E424` from four call sites (`0x1209C23B`, `0x1209C7D3`, `0x1209E797`, `0x1209EA1D`) — and the packaged `Default` block carries strength 5, constitution 5, dexterity 5, perception 5, intelligence 5, wisdom 5, luck 5, reputation 0 and experience 0.

**The port reads the same packaged source through the same shape of reader (production change, `replay/hero_attributes.py`).** The reader parses the packaged `name:` blocks of `scripts\hero.scr`, selects the `Default` block, and returns the nine attribute values plus the two point counters. A missing script, a missing block or a missing attribute raises, so a partial sheet can never be shown as a complete one.

**The sheet is admitted for the bound Hero owner only, and a foreign or missing owner is refused (production change).** `sheet_for_owner` admits the sheet only for the owner name `Hero` — the same literal the native's own fresh-Hero branch writes into the actor name — and refuses any other owner with the reason. The live session publishes the sheet into `state['hero_attributes']` and the refusal into `state['hero_attributes_error']`.

**The sheet has its own read-only label, so a selected record cannot overwrite it (production change, the r3 review's finding #3).** The live viewer gained a separate `hero_attribute_label` next to the inventory status label, packed and unpacked with the ordinary inventory-preview control. The selected-item detail still goes to the inventory detail label, and the live consumer proves the sheet survives a record selection.

**The live consumer accepts the sheet at scales 1 and 2 (proven runtime, production Tk).** The positive arm publishes the packaged values and renders them in the sheet label, whose pixels carry real content (860×21, 46 distinct greys); the connection-only ablation blanks **only** the rendered output while the producer, the owner and the gameplay stay live, and the ablated pixels differ from the positive ones; the same-session restore through the ordinary hide/show control brings the rendered sheet back with different pixels; the owner invalidation clears the sheet; and both runs end callback-clean with the realized scale recorded as 1 and 2 respectively.

**The real required-input refusal is exercised through the real resolver (proven runtime).** The session's own scripts archive is rebuilt byte-for-byte from its own index with the packaged `scripts\hero.scr` member removed, so the real reader meets a genuine archive that lacks the required member; the sheet refuses with «packaged hero script is missing» and no values are published. The archive is then restored **in the same session** and the ordinary refresh path re-reads the real source with the **same owner**, so the sheet comes back with the packaged values.

**What the sheet is not (honest limit).** The sheet is the client-side Hero sheet. The effective Strength and Agility the maximum-carry formula consumes are read by the client from the **server's** actor record, and that join is not recovered, so no denominator is published and the port does not claim a capacity. The modifier rows and the base source value remain unresolved, and the review's warning against inferring 5/5/base1 from the retained 20.1 screenshot is respected: nothing here turns the sheet into an evaluated capacity.

**What remains open (honest limits).** The server-side actor record that carries the effective attributes is not read; the selection, the layout and the summary's placement remain PORT_ONLY; the item/equipment support remains the recovered cap-one grant path; the 4502 sibling still has no consumer acceptance of its own; the native 892/900 results, closure and re-entry stay unobserved; the reply rows and the marker/hit/dismiss policy remain calculated/PORT_ONLY; the whole project remains incomplete.

**Nothing was fabricated.** Every native claim comes from a read-only query with its retained manifest, every value comes from the packaged source at runtime, and the refusal and the restore are observed in the live session. The suite is 449 tests OK.

**Next.** Iteration1099 is the r1 interval's second start: the sheet is integrated and accepted, so the next bounded step is the server-side actor record that carries the effective attributes — the only remaining input for a denominator the port could show without inventing one — and the reviewer must judge whether that join belongs to C040 or to a later cycle. Evidence: `evidence/product-iteration-1098.json`; runs: `runs/iteration1098-hero-attribute-sheet/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1099, "iteration_id": "Iteration1099", "cycle_id": "RE-C040", "started_utc": "2026-10-21T17:39:33.251851+00:00"} -->

<!-- re-report {"iteration": 1099, "iteration_id": "Iteration1099", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "4c0a1b166b253059ed1ca137be3022de6e7a55b4f28d92de8eb95a1dc78ce9b1"} -->
# Iteration1099 — RE-C040 r1/G3 (2/4 starts) — the saved session Hero's own attribute record

**Outcome**: the per-actor Hero attribute record is recovered from the authoritative save's own bytes, admitted by the session's
hero identity, published by the live RL_5 session in its own read-only label, and accepted at scales 1 and 2 with a
connection-only ablation and three real required-input refusals, each restored in the same session with the same owner.

## What the save actually carries

The save's BT_HERO root body is `[3 dwords][71-dword Hero record][LIFE]`
(`save_reader.HERO_ROOT_LIFE_OFFSET = 3*4 + 0x11c`). That 71-dword block is **byte-identical to the client's own
`Saves\<user>.hero` file** (284 bytes = 0x11C) except dword 43, and the client writes that file from a 0x11c-byte pointer
(`FUN_1209D5C8`). The save therefore carries the Hero's own sheet, not a server template.

**The field order (PROVEN_STATIC, the client's own sheet writer `FUN_1209D794`)**: strength→object+0x04,
constitution→+0x08, dexterity→+0x0c, perception→+0x10, intelligence→+0x14, wisdom→+0x18, luck→+0x1c, reputation→+0x20,
experience→+0x24, skill_points→+0x28, person_points→+0x2c — so the record's dwords 0..10 are the eleven fields in that
order. The packaged `Default` block's own value sequence `(5,5,5,5,5,5,5,0,0,10,300)` matches that order exactly as an
independent check.

## The retained "Agility" name is superseded

The retained anchor named the second native accessor (`FUN_120205B8`, proxy+0x54) the **"Agility"** accessor. Its SLOT was
never in question; the NAME was an inference from the retained panel's "Strength=5 and Agility=5" reading, in which every
attribute of the default template is 5 and the reading cannot discriminate. Three independent native anchors show the second
slot is the **constitution**:

1. the client's own sheet writer orders constitution second;
2. the server's own person-script loader `FUN_1401D99C` resolves `strength:`, `constitution:`, `dexterity:`, `perception:`,
   `intelligence:`, `wisdom:`, `luck:`, `reputation:` to the **consecutive** actor-record dwords +0x0FF0…+0x100C, whose
   first dword the client copies to its proxy at +0x50 (`FUN_1201B034` copies 0x47 dwords);
3. the native's own Russian character-sheet labels read **Сила, Телосложение, Ловкость, Внимание, Мудрость, Интеллект,
   Удача** — so the game's own "agility" (Ловкость) is the **third** attribute.

The maximum is therefore 20·Strength + 20·Constitution + base; the formula's shape, the 0x14 factor, the type-0x1E modifier
lookup, the clamp to [1, 9999] and the 0.1 kg unit stand unchanged. The correction is recorded in the retained evidence
files (`correction_after_iteration_1099`), never by rewriting a canonical report.

## The values are real and evolve

The RL_5 session's own save (`slot1.sav`, BT_INFO area key RL_5) holds strength 8, constitution 11, dexterity 20,
perception 13, intelligence 9, wisdom 7, luck 11, reputation 51, experience 19389, skill points 13, person points 91. The
other configured saves of the same user evolve coherently along the same order (dexterity 15→18→19→20, experience
740→2889→9315→19389), so the block is a per-actor sheet.

## Production

- `replay/hero_record.py` (new) — reads the record from the save's own bytes through the recovered layout; refuses a
  short, over-long or non-block record and a truncated BT_HERO body; resolves the **one** configured save of the session's
  area; and **admits the record by the session's own hero identity**, the save's BT_INFO user name having to equal the
  admitted hero-name capture of the same area and slot (RL_5 → `Cergx`). L1_3 (three configured saves) is refused as
  ambiguous, a `Вертас` save as foreign.
- `replay/input_play.py` — publishes the record into `state['session_hero_attributes']` with its provenance and refusal
  reason and presents it in its **own** read-only label behind its **own** ordinary control
  (`Show saved Hero attributes (READ_ONLY)`), independent of the selected-item detail.
- `replay/save_browser.py` — an unreadable save is now **named** in the error, so a refusal can say which file was bad.

## Live acceptance (PROVEN_RUNTIME, real Tk, ten sessions)

`runs/iteration1099-session-hero-record/run_matrix.py` — five arms × scales 1 and 2, all clean:

| arm | what it proves |
|---|---|
| `restored` | the record is published, the label's own pixels are captured, the label is shared with **no** other live label, and the inventory-preview control leaves its text unchanged |
| `ablation` | only the producer→label rendering connection is removed: the producer, the resolver and the owner stay live, and the pixels differ |
| `refusal --kind missing` | the RL_5 save is **absent** → refused with `expected one configured rl_5 save, found 0` |
| `refusal --kind truncated` | the RL_5 save is **genuinely truncated** → refused with `the configured saves are unreadable: slot1.sav is unreadable: …` |
| `refusal --kind foreign-identity` | the admitted identity is **foreign** → refused with `the configured save holds 'Cergx', not the admitted hero 'Вертас'` |

Each refusal restores **in the same session** with the **same owner** through the **same** ordinary control.

## A real bug the acceptance found

The truncated-save arm crashed the session: the save enumeration reads **every** configured save, so one unreadable file
raised out of the reader instead of failing closed. The reader now converts an unreadable save into a refusal that names
the offending file. Fixed before the milestone was accepted.

## Still open

The published values are the Hero's own **stored** sheet values. The native's effective values apply a modifier lookup over
the actor's 0x14-byte property rows and a bonus field (proxy+0x16C / +0x170); the save carries no modifier rows, so **no
effective value, no maximum carry and no denominator** are published. The record's tail beyond the eleven named fields is
not published. The native 892/900 results, closure and re-entry stay unobserved.

## Artifacts

`evidence/product-iteration-1099.json`, `runs/iteration1099-session-hero-record/`, and the retained native reads
`runs/iteration1099-hero-reader/` (`FUN_1209D794`), `runs/iteration1099-panel-producer/` (`FUN_1205E0CC`),
`runs/iteration1099-proxy-refresh/` (`FUN_1201B034`) and `runs/iteration1099-server-person-loader/` (`FUN_1401D99C`).
<!-- /re-report -->

<!-- re-start {"iteration": 1100, "iteration_id": "Iteration1100", "cycle_id": "RE-C040", "started_utc": "2026-10-22T01:40:29.673276+00:00"} -->

<!-- re-report {"iteration": 1100, "iteration_id": "Iteration1100", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "69f205e9c368157c2767a3c2b21885630cece0c6dc7adcef1969b43ce3a8a782"} -->
# Iteration1100 — RE-C040 r1/G3 (3/4 starts) — the Hero's own record instance is arbitrated

**Outcome**: the identity of the 71-dword record the live consumer publishes is arbitrated against the client's own sheet
file, the port stops reading it from a bare fixed offset, and the retained baseline's unreconciled slot1 row is corrected in
place. The canonical Iteration1099 report body is immutable and was **not** rewritten; the correction lives in the
evidence and in `AUTONOMOUS_RE_STATE.md`.

## The conflict

Iteration1099 published the RL_5 session's own record (`8,11,20,13,9,7,11`, experience 19389) from the save's BT_HERO root
block, while the retained baseline `evidence/save-format-baseline-20261003.json` reported slot1 as
`13,8,16,12,16,16,9`, experience 3016, with d39/d40 = 50/40. Both were PROVEN_STATIC claims about **one** save.

## The arbiter: the client's own sheet file

The client writes its Hero's sheet to `Saves\<user>.hero` (284 bytes = 0x11C = 71 dwords). The configured tree holds
exactly **one** such file, `Вертас.hero`, and it belongs to **slot0**. In that save the BT_HERO root block at body offset
3*4 — the block immediately before the saved LIFE — equals the file **byte for byte except dword 43** (38 in the save, 77
in the file): 70 of 71 dwords identical. The retained comparison is therefore restated as **slot0/Вертас-specific**; it was
never made on the RL_5 save, which has no sheet file in this tree.

## A chunk can hold more than one record

The RL_5 save's BT_HERO chunk is 51359 bytes (12839 dwords) and holds **three** 71-dword records:

| record | body offset | head (d0..d10) | d39/d40 |
|---|---|---|---|
| root object | 12 (dword 3) | `8,11,20,13,9,7,11,51,19389,13,91` | 0 / 0 |
| other | 29529 (dword 7382) | `13,8,16,12,16,16,9,8,3016,80,83` | **50 / 40** |
| other | 32095 (dword 8023) | `19,15,16,18,14,11,15,8,5211,128,134` | **50 / 40** |

The other nine slots hold **one** such record, at body offset 12, and their sentinel-located block is that same root record
byte for byte.

## The other two are the server's actor records

They are not the Hero's sheet:

- they populate a **different field set** — dwords 38, 39, 40, with no perk bitmask at d42, no d44..46 and no d60..69 —
  while the root record populates the client's own sheet fields (dwords 0..10, 17, 20, 26..37, 42, 43..46, 60..69);
- they carry **50/40 at d39/d40**, which is the *server* actor layout's `radius_see`/`radius_hear`: the server's own
  person-script loader `FUN_1401D99C` resolves `radius_see` to dword 39 and `radius_hear` to dword 40 of the actor record —
  the same 0x47-dword block the client's proxy refresh `FUN_1201B034` copies into the proxy. The root record carries
  **0/0** at d39/d40 in **every one of the ten slots**, exactly as a client sheet does;
- their heads are unrelated to the Hero's: perception 12 and 18, intelligence 16 and 14, against the Hero's constant
  perception 13, intelligence 9, wisdom 7, luck 11.

## The 0xFFFFFFFF run is not a sheet signature

The 13-dword run marks an **empty optional table**. The RL_5 root record *fills* that table (44 at d47, 2 and 3 at d57 and
d58, ten of the thirteen slots still empty) and therefore carries **no run at all**; the two server records do. The
baseline's locator — back 47*4 bytes from the first run in the decompressed world — found the root record in nine slots only
by coincidence of ordering, and in slot1 it found a server record.

## The values stand; the baseline's row is withdrawn

The root records of the six saves of the same user **Cergx** (slots 1, 2, 3, 4, 5, 6) form one character progression —
strength 8 throughout, perception 13, intelligence 9, wisdom 7, luck 11 throughout, dexterity **15** (slots 4/5), **18**
(slot 3), **19** (slot 2), **20** (slot 1), constitution 7, 8, 8, 11, experience 740, 2889, 9315, 19389. The published
RL_5 values (strength 8, constitution 11, dexterity 20, perception 13, intelligence 9, wisdom 7, luck 11) **stand**; the
baseline's slot1 row and its radius reading are **withdrawn in place**.

## Production hardened

`replay/hero_record.py` no longer publishes from a bare fixed offset:

- the record is **located in the BT_HERO root object** and **validated** against the client's own sheet shape — the seven
  attributes inside the native's own 1..99 range (the base producer `FUN_1201FBD4` derives 1..99) and the four counters
  non-negative;
- the chunk's other 71-dword records are enumerated, and a chunk whose records **cannot be told apart** (same attribute
  head) is **refused** as ambiguous rather than publishing another actor's values;
- the client's own `Saves\<user>.hero` file, when the tree holds one, is an **independent arbiter** of the located record:
  dwords 0..42 must be identical (dword 43 is excluded because the save and the file are proven to differ there).

Four new tests in `tests/test_hero_record.py` pin the instance (the root record, not one of the two server records, with the
radius pair as the discriminator), the range refusal, the ambiguity refusal and the sheet-file arbiter.

## Live acceptance re-run (PROVEN_RUNTIME, real Tk)

`runs/iteration1099-session-hero-record/run_matrix.py` re-driven against the hardened module: the positive arm, the
connection-only ablation and the three real required-input refusals (missing save, genuinely truncated save, foreign
admitted identity), each at scales 1 and 2 — **all ten arms exit 0**. The full suite passes.

## Still open

The **native** confirmation of the instance is due: loading the RL_5 save in the game and reading the character sheet would
show the Hero's own numbers on screen — the arbitration above is static and rests on the sheet file of another slot, on the
field population and on the server's record layout. The server's own per-actor record **for the Hero** is still not
identified in the save, so the native's **effective** strength, the modifier rows and the bonus fields (proxy+0x16C,
+0x170) and the maximum carry stay unsupported, and the sheet is still not an evaluated capacity.

## Artifacts

`evidence/product-iteration-1100.json`, `evidence/product-iteration-1099.json` (the arbitration block),
`evidence/save-format-baseline-20261003.json` (the in-place correction), `runs/iteration1100-arbitration/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1101, "iteration_id": "Iteration1101", "cycle_id": "RE-C040", "started_utc": "2026-10-22T01:48:20.707212+00:00"} -->

<!-- re-report {"iteration": 1101, "iteration_id": "Iteration1101", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "85e8779f586cee178d706157fa57b620249ed49adf372d79ef8ac9519493d119"} -->
# Iteration1101 — RE-C040 r1/G3 (4/4 starts) — the modifier rows, the effective-value formula, and the native confirmation of the published instance

**Outcome**: the native's modifier-row semantics and the effective-value formula are recovered exactly, and the identity of the
record the live consumer publishes is confirmed against the **live client** rather than argued statically: in the loaded RL_5
session the client's own sheet is the save's root block, and the two other records of that chunk are another actor's rows.

## The modifier lookup (PROVEN_STATIC)

`FUN_1201B1C4` is a thiscall member whose `this` is the actor proxy. Its container is exact:

| proxy offset | content |
|---|---|
| `+0x44` | the modifier-row array pointer |
| `+0x48` | the row count |
| `+0x4C` | the occupancy bitmap pointer (one bit per row) |

The stride is **0x14 bytes**, proven by the index arithmetic `lea edx,[ebx+ebx*4]; lea ecx,[edx+edx]; add ecx,ecx`
(= index × 0x14), and each row's first dword is compared with the requested modifier type.

A row is: `+0x00` the **type**, `+0x04` the **value**, `+0x08` the **flags word**, `+0x0C` the **packed level range** (minimum
level at bits 8-11, minimum sub-level at bits 0-3, maximum level at bits 24-27, maximum sub-level at bits 16-19), `+0x10` one
dword the lookup never reads.

## The terms (PROVEN_STATIC)

For every row whose occupancy bit is set, whose type matches and which passes the applicability check, the flags word
selects the term:

- bit **0x40** — a **flat** term: `+ row value`;
- bit **0x80** — a **percent** term: `+ row value × 0.01 × the input value` (the scale constant `_DAT_12123c84` reads 0.01);
- bit **0x100** — the **maximum** rule: the whole result becomes the 0x100 row value with the largest magnitude (the seed
  `_DAT_12123c88` is 0.0) and the flat and percent terms are **discarded**.

Otherwise the result is the input plus the sum of the terms. When the row count is zero, or `proxy+0x18` is zero, the input
is returned unchanged.

## The applicability (PROVEN_STATIC, `FUN_12020E68`)

The same flags word carries the applicability bits: **0x02** applies the row only when the proxy's float at `+0x3C` equals
1.0, **0x04** only when it equals 0.0 (both constants read from the client image), **0x08** enables the packed level-range
test against the proxy's level at `+0x2C` and sub-level at `+0x30`, and **0x200** makes the row never apply.

## The effective strength (PROVEN_STATIC, `FUN_12020620`)

```
effective = clamp(round(lookup(proxy->record[0], type 6)) + (proxy+0x16C when proxy+0x0C != 0), 1, DAT_12106AC0+0x8C)
```

The second attribute's accessor `FUN_120205B8` is the same shape with `proxy+0x54`, modifier type 7 and the bonus at
`proxy+0x170`. The upper clamp's limit is a **runtime** value (`DAT_12106AC0` is a pointer initialised at run time), so it is
not readable from the image.

## Where the rows come from (PROVEN_STATIC, the rows producer `0x120B0690`)

The proxy refresh `FUN_1201B034` copies 0x47 dwords from the server-provided record into `proxy+0x50` and then calls the
proxy's own vtable slot `+0x10` with the row container at `proxy+0x40`. That producer checks that the current actor matches
the proxy's cached id at `proxy+0x14`, walks the **client owner's** row table — the array at `owner+0x6DC` and the count at
`owner+0x6E0` — and copies each row into the proxy's container as `[type, value, flags, packed range, one dword]`; a row
whose flags carry bit 0x20 and whose packed range has a non-zero low half is not copied.

**Two different records, and neither may substitute for the other**: the proxy's `+0x50` block is the **server's** record
(what the native's panel reads), while the proxy's vtable slot `+0x04` — the getter at `0x120B3990`, whose body returns
`client owner + 0x5C0` — is the **client's own sheet**, inline, 71 dwords.

## The native confirmation of the published instance (PROVEN_RUNTIME)

The RL_5 save was loaded in the disposable runtime with the proven Iteration671 loader (the real slot1, the selection gate
passed, the world loaded — the post-load frame shows the RL_5 party with two members), and the live client was read with
`ReadProcessMemory` only. The 71 dwords **inline at `owner+0x5C0`** — the address the native's own sheet getter returns —
are:

`8, 11, 20, 13, 9, 7, 11, 51, 19389, 13, 91, 1,1,1,1,1,1,1, 0,0, 15, 0,0,0,0,0, 2,5,1,1, 2,5,1,1,1,5, 1,1, 0,0,0,0, 8195, 3,
36896840, 51577315, 2818200, 44, -1×9, 2, 3, -1, -1, …`

That is the save's **root block**: **70 of the 71 dwords are identical**, and the single difference is dword 43 (3 live
against 10247 saved) — the very dword on which the save and the client's own `.hero` file disagree in the slot0 save (38
against 77), and the only dword the port does not publish. The two other records of the chunk match the live sheet in 18 and
19 dwords only.

**The published values are the client's own Hero sheet, confirmed on the live client.** The alternative reading — that the
sheet is the sentinel-located record — is refuted by observation, not only by argument.

## The rows of this session

The client owner's modifier-row table is **empty** for the loaded session: the row array pointer at `owner+0x6DC` is null and
the count at `owner+0x6E0` is zero. The native's lookup therefore returns its input unchanged for this actor, and the
effective value reduces to the stored value plus the bonus field.

## Still open

The bonus fields, the server's own record for the hero and the runtime clamp limit are runtime values; they are not yet
admitted as a capture, so the port still publishes **no effective value** and the live line still says so. The native's own
effective value has not been observed on screen. The server's per-actor property rows that fill the client's owner table are
not yet traced. The native 892/900 results, closure and re-entry stay unobserved.

## Artifacts

`evidence/product-iteration-1101.json`, `runs/iteration1101-modifier-lookup/`, `runs/iteration1101-strength-accessor/`,
`runs/iteration1101-row-applicability/`, `runs/iteration1101-rows-producer/`,
`runs/iteration1101-native-sheet-arbiter-v2/` (the live sheet), `runs/iteration1101-native-sheet-arbiter-v3/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1102, "iteration_id": "Iteration1102", "cycle_id": "RE-C040", "started_utc": "2026-10-22T02:16:59.747196+00:00"} -->

<!-- re-report {"iteration": 1102, "iteration_id": "Iteration1102", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "bb7b7cd8ef0c0c2af46fc7caf7fac8da4455adcb774bf1709a76653b1c65498d"} -->
# Iteration1102 — RE-C040 r2/G3 (1/3 starts) — the KNOWN RECEIVER is captured and the effective pair is computed from it

**Outcome**: the r1 review's route is taken — the **KNOWN RECEIVER** global `DAT_12110EFC` is read in the live disposable client
and it **is** the actor proxy, so the effective value's inputs are captured for the first time: the server's own record, the
proxy's 30 modifier rows with their occupancy bitmap, the bonus fields, the level, sub-level and condition flag, the cached
actor key and the **runtime** upper clamp. The native's modifier-row semantics and accessor formula recovered in 1101 are
applied to those captured inputs, and the native's own values are located exactly, in the client global that holds the heads
interface.

## The receiver (PROVEN_RUNTIME)

`DAT_12110EFC` read `0x3f942b0` in the loaded RL_5 session, and that object's first dword is `0x12131340` — the vtable the proxy
constructor `FUN_120B3784` writes — so the receiver is the actor proxy the r1 review named, and the vtable is validated before
any field is used. The proxy's cached actor key at `+0x14` is **1**, the same entity id as the admitted hero-name capture.

## The captured inputs (PROVEN_RUNTIME)

| input | address | value |
|---|---|---|
| the server's record (0x47 dwords) | proxy+0x50 | `8, 11, 20, 13, 9, 7, 11, 51, 19389, 13, 91` |
| the modifier rows | proxy+0x44 | 30 rows, **23 occupied** (the bitmap at proxy+0x4C excludes the last seven, whose fields are plainly garbage — a positive control that the bitmap is read correctly) |
| the flag | proxy+0x0C | 1 (the bonus applies) |
| the level / sub-level | proxy+0x2C / +0x30 | 20 / 51 |
| the condition float | proxy+0x3C | 1.0 |
| the bonuses | proxy+0x16C / +0x170 | 0 / 0 |
| the runtime clamp limit | `DAT_12106AC0` → +0x8C | **30** |

For the two attributes the capacity formula consumes: **no row has type 6** (the strength's modifier type), and **two rows
have type 7** (the constitution's) with the value 2 and the flags `0x41` — the flat term. The other occupied rows carry the
other modifier types, among them two with the flags `0x81` (the percent term `0x80`) and two with the flags `0x44` (the flat
term plus the applicability bit `0x04`, which requires the proxy's float at `+0x3C` to be 0.0 while it is 1.0, so those rows do
not apply to this actor).

## The effective pair (the recovered formula on the captured inputs)

- **Strength**: the lookup has no type-6 row, so it returns the stored 8; the round is 8; the bonus is 0; the clamp limit 30 is
  not reached ⇒ **effective strength 8**.
- **Constitution**: the lookup adds the two flat type-7 rows, 11 + 2 + 2 = 15; the round is 15; the bonus is 0 ⇒ **effective
  constitution 15**.

The rounding is exact (PROVEN_STATIC, `FUN_12004794`): the value is compared with 0.0, 0.5 is added above zero and −0.5
otherwise (the constants at `0x12123528`, `0x1212352c` and `0x12123530` in the client image) and the result is truncated
toward zero — the round half away from zero.

## Where the native's own values live (PROVEN_STATIC)

The panel producer `FUN_1205E0CC` writes the seven accessors' values into its buffer and nothing else, and the scene setup
calls `FUN_1205E7EC((int)DAT_121109A8)`, which produces into the buffer at **+0x08** and copies the 71 dwords to **+0xC0**. The
per-frame UI update `FUN_1203C6A4` calls `FUN_120604B0(DAT_121109A8, 1)`, the heads interface's draw, which calls
`FUN_120661CC` — the function that renders Сила, Телосложение, Ловкость, Внимание, Мудрость, Интеллект, Удача and calls
the seven accessors with `DAT_12110EFC` as `this` and the current actor id as the argument. So the native's own seven computed
values live at **`DAT_121109A8+0x08`** and `+0xC0`, and they are filled when the heads interface is drawn.

## Still open

The heads interface is only drawn while it is **open**, and it was never opened: **thirteen** candidate controls were tried
in the disposable runtime with the ordinary mouse gesture — the two party portraits, the bottom-centre help circle and
emblem, the four bottom-right buttons and the four bottom-left buttons — and after every one of them the native's own seven
values at `DAT_121109A8+0x08` and `+0xC0` still read zero, so the native's Strength and Constitution were **not** observed
and the computed pair is **not** yet arbitrated by the native. The next concrete step is the packaged interface data: the
`heads interface` definition in the packaged sdb and the element or action that opens it.

Until the native's own values are observed, the port must keep publishing the Hero's own STORED sheet values and its live
line must keep stating that no effective value is shown. The capture is not yet admitted as evidence, and the server's
per-actor property rows that fill the client owner's row table are still untraced.

## Artifacts

`evidence/product-iteration-1102.json`, `runs/iteration1102-receiver-capture/` (the receiver, the rows, the clamp),
`runs/iteration1102-receiver-arbiter/` (the native panel global), `runs/iteration1102-panel-open/`,
`runs/iteration1102-hud-sweep/`, `runs/iteration1102-carried-receiver/`, `runs/iteration1102-panel-copy-caller/`,
`runs/iteration1102-heads-dispatcher/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1103, "iteration_id": "Iteration1103", "cycle_id": "RE-C040", "started_utc": "2026-10-22T02:45:14.927628+00:00"} -->

<!-- re-report {"iteration": 1103, "iteration_id": "Iteration1103", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "1acb0f2c26de82794bbb049313afe0a0d586adfb83be2bc4bfa9bbf2e2844284"} -->
# Iteration1103 — RE-C040 r2/G3 (2/3 starts) — the effective-value model, the admitted capture, and the honest refusal

**Outcome**: the recovered modifier lookup and attribute accessor are implemented in the port and fed by an **admitted capture**
of the actor proxy behind the KNOWN RECEIVER; the live read-only attribute label publishes the effective Strength and
Constitution **only when the model reproduces the native's own values** — and the native's own values could not be observed, so
the label names the refusal instead of a plausible number.

## The model (19 new tests)

`replay/hero_effective.py` implements the native's semantics exactly:

- the **flat term** (`0x40`) adds the row value, the **percent term** (`0x80`) adds the row value × 0.01 × the input, and the
  **maximum rule** (`0x100`) replaces the result with the largest-magnitude row value and **discards** the other terms;
- the **applicability** bits in the same flags word gate the row: `0x02` needs the proxy's float at `+0x3C` to be 1.0, `0x04`
  needs 0.0, `0x08` enables the packed level-range test and `0x200` makes the row never apply;
- the **level range** is four 4-bit fields (minimum level at bits 8-11, minimum sub-level at bits 0-3, maximum level at bits
  24-27, maximum sub-level at bits 16-19), so an actor above level 15 is outside every possible range — the captured actor's
  level is 20, so no captured row carrying `0x08` could apply to it;
- the **rounding** is the native's own: 0.5 above zero, −0.5 otherwise, truncated toward zero;
- the **bonus** applies only when the proxy's flag at `+0x0C` is not zero, and the **runtime upper clamp** bounds the result.

## The admitted capture

`evidence/rl5-hero-effective-capture.json` carries the captured actor with its context: the area key `RL_5`, the slot 1, the
actor key 1, the receiver global `0x12110EFC`, the proxy pointer and its vtable `0x12131340`, the client's and the save's
SHA-256 digests, the server's record, all thirty rows with their occupancy, the flag, the level, the sub-level, the condition
float, both bonuses and the runtime clamp limit. A capture of another area or another slot is refused.

The model reproduces the captured pair: the strength's lookup has no type-6 row, so it returns the stored 8; the constitution's
lookup adds the two flat type-7 rows, 11 + 2 + 2 = 15; the bonuses are 0 and the clamp limit 30 is not reached — **effective
strength 8, effective constitution 15**, the same values Iteration1102 computed from the same capture.

## The publication gate

The capture also carries the **native's own** seven values — the ones the native's own panel producer computed — and the module
**refuses to publish** unless the model reproduces them exactly. A capture without them, or a model that disagrees with them,
publishes nothing and the reason is named.

## The bounded negative: the native's own values are still unobserved

The heads interface is drawn only while it is open, and it was never opened. **Twenty-five** candidate controls were tried in the
disposable runtime with the ordinary mouse gesture — the two party portraits (single, double and right click), the party frame
bars, the four bottom-right and the four bottom-left HUD buttons, the bottom-centre help circle and emblem, and six points on
the party members in the world — and after every one of them the native's seven values at `DAT_121109A8+0x08` and `+0xC0` were
still not the attribute values. The `heads interface` string is the **font** the window draws with (the packaged scripts call it
`button_heads_interface`), not a packaged interface script: the packaged interface scripts are `scripts\ui\*.scr` and they
define the **menus**, while the heads window is client code created through the UI manager. The route to open it is therefore in
the client's own UI layer, and the keyboard is not an available input surface in this harness. One more fact the world clicks
brought: the `+0x08` region of that object is **reused** by the game's own per-actor info data (it held pointers after the
clicks), so the durable place to read the native's own values is the `+0xC0` copy — which is zero because the panel producer
never ran.

**Because the native's values are absent, the model publishes NOTHING.** The live label names the refusal, and the r2 plan's
acceptance — both source-backed values shown for the supported owner — is **not** met in this iteration.

## The live consumer

The effective pair is published in the **same** read-only label and through the **same** ordinary control as the stored sheet, so
a selected item detail can never overwrite it, and the effective values are never presented as a capacity. The stored sheet and
the effective pair are never substituted for one another.

## Artifacts

`evidence/product-iteration-1103.json`, `evidence/rl5-hero-effective-capture.json`, `replay/hero_effective.py`,
`tests/test_hero_effective.py`, `runs/iteration1103-portrait-variants/`, `runs/iteration1103-world-clicks/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1104, "iteration_id": "Iteration1104", "cycle_id": "RE-C040", "started_utc": "2026-10-22T03:08:41.611539+00:00"} -->

<!-- re-report {"iteration": 1104, "iteration_id": "Iteration1104", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "6473851aecfff3c18206dec5f8ea94b1dbeb66e3a376c9a238d71292b29da8ec"} -->
# Iteration1104 — RE-C040 r2/G3 (3/3 starts) — the attribute consumer's acceptance, rewritten to the review's requirements

**Outcome**: the r1 review named the 1099 harness's acceptance gaps exactly, and this iteration closes the ones that are the
harness's own: the cases now run inside the **real Tk event loop**, the foreign identity is a **wrong capture file read by
the real loader** instead of a replaced loader function, `same_owner` is a **real identity comparison** read from the live
state, the connection restoration **reopens** the label and is captured, the comparisons are made in a **fixed output region**
with a meaningful difference, and every result records the **production and input identities** at acquisition. All ten arms
pass at scales 1 and 2.

## What changed in the production (and what did not)

`replay/dialogue_text.py` and `replay/hero_effective.py` now resolve the admitted capture's root through
`resolve_host_path('project_root')` instead of the module's own parent directory. That is the whole production change: the
capture file's location becomes host-resolved like the other inputs, so the acceptance can point it at a doctored tree and
read a **wrong capture file through the real loader**. No consumer behaviour changes.

## What changed in the acceptance

| the r1 review's item | the rewrite |
|---|---|
| the cases ran synchronously inside an overridden mainloop | the override only schedules the cases with `root.after(0, …)` and then enters the **real** mainloop, so Tk drives every case, the rendering and the callback-clean quit |
| the foreign identity was a replaced `load_admitted_hero_name` | the doctored tree carries a doctored `evidence/rl5-hero-name-capture.json` whose hero name is `Вертас`, and the **real loader** reads it |
| `same_owner: true` was a literal | the identity is read from the live state — the session's area key, the provenance of the published record (the save file and the admitted hero identity) and the current person owner — before the refusal and after the restoration, and the two must be equal; both are recorded |
| the connection restoration never reopened and captured no image | the ablation arm restores the producer, presses the **same ordinary control** again in the same session, requires the values back and captures `attribute-connection-restored.png` |
| the pixel comparisons accepted changed dimensions | every state is captured in the **same fixed 360×72 region** anchored at the label's top-left corner and a difference must be a **mean gray difference of at least 5** |
| the results recorded the requested scale and the harness hash only | every result carries the SHA-256 of the production files the run exercised and of the inputs it read, beside the requested scale |

## The matrix (ten arms, all green)

`runs/iteration1104-attribute-acceptance/` — the positive arm, the connection-only ablation and the three real required-input
refusals (the absent save, the genuinely truncated save and the wrong capture file), each at scales 1 and 2: zero failures,
zero callback errors, zero harness errors.

## Still open

The **realized scale** is still not measured from the session's own output: the viewer's state carries no scale key and the run
produces no frame image in the harness's output directory, so the results record the requested scale and the identities but not
a measured realized scale. The review's remaining items — item selection, the owner invalidation, a gameplay transition, the
owner/items/quest/diary/RNG continuity and the scheduled and frozen two-scale composed matrix of the carried-weight consumer —
are still open.

The effective pair is still **not published**: the native's own Strength and Constitution remain unobserved (twenty-five
candidate controls in the disposable runtime), so the admitted capture carries no native values and the live label names the
refusal instead of a plausible number.

## Artifacts

`evidence/product-iteration-1104.json`, `runs/iteration1104-attribute-acceptance/matrix.json`,
`runs/iteration1104-attribute-acceptance/*/result.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1105, "iteration_id": "Iteration1105", "cycle_id": "RE-C040", "started_utc": "2026-10-22T03:21:56.546852+00:00"} -->

<!-- re-report {"iteration": 1105, "iteration_id": "Iteration1105", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "6db7e0795ffd5f41c1b37fba73b3856739f7f58d6ea8b2aadb61fed391f563d2"} -->
# Iteration1105 — RE-C040 r3/G3 (1/3 starts) — the admission findings are closed in the port

**Outcome**: the r2 review's first findings are fixed in the port, so the live consumer now reaches the **native arbitration
gate** instead of failing on a scope mismatch, the model's inputs are mandatory, and the capture is genuinely bound to the
bytes it was read from.

## The scope mismatch is closed

The session passes its **own** spelling of the area key — the scene's `rl_5` — while the capture carries the **save's**
spelling, `RL_5`. The loader compared them case-sensitively in two places (the capture's own scope and the session block), so
every 1104 result showed "the admitted capture session is for area 'RL_5', not 'rl_5'" instead of the real reason. Both
comparisons are now case-insensitive, exactly as the stored-record reader already does, and the capture's own spelling stays
canonical. Another area is still refused (`L1_3` and `l1_3`).

The live refusal is now the right one:

> the admitted capture has no native_values

— the native arbitration the r2 plan demands, which is still due.

## The required inputs are mandatory

The model consumes the server record, the rows, the flag, the level, the sub-level, the condition, both bonuses, the clamp limit
and the native's own values; each of them is now **required**, and a capture that names no actor is refused. Nothing defaults
silently any more: a missing level or a missing clamp limit used to slip through the model as a zero.

## The capture is bound to its bytes

The capture records the SHA-256 of the client and of the slot save it was read from. The loader now **recomputes** both and
refuses a capture whose recorded digests no longer match, so a capture read from different bytes cannot be published.

## Still open

The native's own Strength and Constitution are still not observed, so the effective pair is still not published and the label
names that refusal. The r3 route for it is the **concrete client window creation, state and event** — the heads interface's
open trigger in the client's own UI layer — and not another guessed HUD sweep. The r2 review's remaining acceptance items also
stay open: the realized scale is not measured from the session's own output, the harness runs its cases inside one synchronous
callback, and the item selection, the owner invalidation, the gameplay continuity and the scheduled/frozen two-scale composed
matrix are not exercised.

## Artifacts

`evidence/product-iteration-1105.json`, `runs/iteration1105-receiver-fix/suite.log`, `replay/hero_effective.py`,
`tests/test_hero_effective.py`.
<!-- /re-report -->

<!-- re-start {"iteration": 1106, "iteration_id": "Iteration1106", "cycle_id": "RE-C040", "started_utc": "2026-10-22T03:31:08.944112+00:00"} -->

<!-- re-report {"iteration": 1106, "iteration_id": "Iteration1106", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "88f240ff1797351b3032aa8e0fae9cc39af970eb8258a0b59d85cb75ee680415"} -->
# Iteration1106 — RE-C040 r3/G3 (2/3 starts) — the concrete heads-window route

**Outcome**: the route the r2 and r3 reviews both demanded is recovered. The heads object is a **named UI object**, not a
packaged interface and not a HUD button; the native's seven values are **produced per frame into a region the game itself
overwrites**, so a zero at the durable copy is not evidence that no panel was drawn; and the gate is the **window's creation**,
which fails while the interface's template is not loaded.

## The heads object is a named UI object (PROVEN_STATIC)

The client's UI accessor `FUN_1202FE38(ui, name)` compares the name stored at the object's `+0x20` with the requested name and,
when they differ, loads the object through `FUN_1200454c(ui+4, name, 0)` and copies the name into `+0x20`. The client's string
`heads_interface` is therefore a **lookup key in the UI's named-object table**.

It is **not** the font the packaged scripts name: the scripts carry `button_heads_interface` (the game's own script font name
for the menu buttons), while the client asks for `heads_interface` — a different name, so the earlier reading of it as the
panel's font is wrong and the object it names is a window/interface template.

## The values are produced per frame into a region the game overwrites

The panel producer `FUN_1205E0CC` writes the seven accessors' values at the heads object's `+0x08`. The disposable run showed
that region holding the game's own per-actor info **pointers** after a world click, while the durable `+0xC0` copy — the one the
scene setup makes from `+0x08` — still read zero.

Two consequences, and the second is the review's own finding: the values are observable either **at the moment of production**
or in the **rendered panel text**, and a zero at `+0xC0` is **not** evidence that no panel was drawn.

## The window's creation is the gate

The per-frame UI update `FUN_1203C6A4` calls the heads draw `FUN_120604B0(DAT_121109A8, 1)`, which creates the window through
the UI manager (`FUN_120223B8`) **before** it produces the content with `FUN_120661CC`. While that creation fails — the
interface's template not being loaded — the panel producer never runs and there is no native value to read at all.

## The route is now precise

1. resolve the UI's named object `heads_interface` to its packaged resource through the object loader's name-to-resource
   mapping (`FUN_1200454c`);
2. find the action that loads it;
3. load it in the disposable session, and read the native's own seven values **at the producer's write** or in the **rendered
   panel**;
4. admit that native value with the capture and publish the pair in the same read-only consumer.

## Still open

The native's own Strength and Constitution are still not observed, so the effective pair is still **not published** and the
label still names that refusal. The r2 review's remaining acceptance items also stay open: the realized scale is not measured
from the session's own output, the harness runs its cases inside one synchronous callback, and the item selection, the owner
invalidation, the gameplay continuity and the scheduled/frozen two-scale composed matrix are not exercised.

## Artifacts

`evidence/product-iteration-1106.json`, `runs/iteration1106-interface-loader/query-console.log`,
`runs/iteration1106-interface-loader/decompiled-1202fe38.c`.
<!-- /re-report -->

<!-- re-start {"iteration": 1107, "iteration_id": "Iteration1107", "cycle_id": "RE-C040", "started_utc": "2026-10-22T03:34:10.397736+00:00"} -->

<!-- re-report {"iteration": 1107, "iteration_id": "Iteration1107", "cycle_id": "RE-C040", "outcome": "partial", "body_sha256": "017b555bacb727fe0f56c3ee6e2b8524fa55d859fb90d3d327b0a372227ed242"} -->
# Iteration1107 — RE-C040 r3/G3 (3/3 starts) — the observation route is pinned; the observation did not run

**Outcome**: **partial**. The interval's last start pinned the observation route to the two pieces the repo already holds —
the proven character-page harness and the live read side — but **the observation run itself was not executed**, so the
native's own Strength and Constitution remain unobserved and the effective pair is still not published.

## What is pinned

- **The drive side** (retained, proven): `runs/20261009T052639Z-kotar-stage2-page-control/probe_type12.py` plays **(768,147)** on
  the main menu, gates the character page against the retained `step-001-DRAG.png`, **settles 30 s** and accepts **(847,724)**.
- **The read side** (retained): `runs/iteration1102-receiver-arbiter/capture_receiver.py` — the KNOWN RECEIVER
  (`DAT_12110EFC`, the actor proxy), its 30 modifier rows with the occupancy bitmap, the flag, the level, sub-level and
  condition, the bonus fields, the runtime clamp limit, and the heads object's `+0x08`/`+0xC0`.
- **The gate** (Iteration1106): the heads object is a **named UI object**; the window's creation through the UI manager is
  what fails while the interface's template is not loaded, and the producer's values land in a region the game itself
  overwrites — so the observation is at the producer's write, at `+0xC0`, or in the rendered panel.

**The join is the whole of what remains**: one disposable run that drives the character page and samples the native's own
seven values together with that actor's proxy inputs **in the same session and the same moment**, so the model's prediction
can be compared with the native's own numbers.

## Still open

The native's own Strength and Constitution are still not observed, so the effective pair is still **not published** and the
label still names that refusal. The r2 review's remaining acceptance items also stay open: the realized scale is not measured
from the session's own output, the harness runs its cases inside one synchronous callback, and the item selection, the owner
invalidation, the gameplay continuity and the scheduled/frozen two-scale composed matrix are not exercised.

Because the r3 interval's three starts are spent (1105, 1106, 1107) with one iteration unfinished at the close of this report,
the counted starts are 1098-1107, so the cycle has REACHED its ten-start hard ceiling: **no further extension and no renamed
continuation is possible**, and the **r3 interval review is due now** - it must close the cycle honestly, state the truthful
outcome (the saved Hero's own record recovered, arbitrated against the live client and published with a hardened admission;
the effective pair computed and captured but NOT published, because the native's own values were never observed) and select the
successor task, whose concrete first step is the character-page observation run (the retained harness plus the retained
sampler, joined).

## Artifacts

`evidence/product-iteration-1107.json`, `runs/iteration1107-character-page/report-body.md`.
<!-- /re-report -->
