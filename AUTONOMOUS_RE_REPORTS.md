<!-- re-reports {"cycle_id":"RE-C169","revision":3,"review_baseline":1760,"N":4} -->

# Active autonomous RE iteration reports

RE-C169 r1/G3/N3; baseline/review1754,cycle0/10,interval0/3,next1755/review by1757 AFTER authentic strategist bridge, verify-transition/STATE alignment/activation and ONE verified acknowledged C168 reporter. DISTINCT outcome: native-backed read-only requirement details for real commander-earned/restored sword532 through existing ordinary item command. Exact .itm writer-to-semantic-reader recovery first, then supported consumer implementation/smoke; no equipment action or eligibility.

C168 CLOSED BLOCKED finalr3: TEN research-only1745–1754,10/10,final interval THREE1752–1754,no product change; all FOUR ORIGINAL reversible-equipment groups unmet. Final plan/full reports archived byte-exact before this reset under reviews/archive/RE-C168/. Prior r1/r2 revision archives remain unchanged. Immediate record source is not an actual fresh producer; initial table copy is not complete recompute-invariance proof. Scalar/skill namespace and saved-versus-calculated-owner corrections remain binding. No global impossibility/native-recording requirement claimed.

Review reviews/review-RE-C168-r3.md; closure/reporter inputs reviews/archive/RE-C168/; ready receipt reviews/transitions/RE-C168-r3-to-RE-C169.receipt.json. C167 COMPLETED/C166 BLOCKED/C157/C158/C162 PARTIAL and missing acceptance unchanged. Project incomplete; optimization UNMEASURED. BACKGROUND ONLY, desktop terminally paused; mode/STOP/pause/owner/roles/standing authorization unchanged. No substantive start by reviewer; STATE/status/RESULTS_RU/LOOP/implementation/tests/evidence untouched.

<!-- re-start {"iteration": 1755, "iteration_id": "Iteration1755", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:04:35.645711+00:00"} -->

<!-- re-report {"iteration": 1755, "iteration_id": "Iteration1755", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "1dd91f3aee5e30a7640f77df729d8ad4f6184c8f6e82c6d499777f179dc11ecd"} -->
Iteration1755 opened RE-C169 on the Client item table and corrected a method assumption; no product change.

**Item table.** `DAT_12110edc` is constructed by `FUN_120a48f8`: vtable `0x1212e8e8`, sub-tables with vtables `0x1212e8ec` (`+0x10`), `0x1212e8f0` (`+0x20`), `0x1212e8f4` (`+0x3c`), and a map object at `[this+0x8]` built by `CALL 0x12003a6c`, with `CALL 0x12020fc8` taking `0x3e8`. `FUN_120a4b24` is the row lookup: a map get at `[this+0x8]` (`CALL 0x12003a1c`) returning the row pointer or zero.

**Predicate reachability.** `FUN_120b2fb8` is referenced only by data slot `0x12131398`, i.e. proxy vtable `0x12131340 + 0x58`, so it is a virtual method. The small helper `FUN_120a9ba8` guards on `[this+0x18]`, calls virtual `+0x58`, and is invoked about six times per caller across roughly twenty UI/actor functions — consistent with per-slot requirement checks.

**Record 532.** The packaged member is 195 bytes: tag 4, template 532, header `(0, 132, 1)`, puppet `puppet\mechi\odnoruch\jelezo\00.bmp`, icon `T_SWORD\One_handed\Jelezo\00.bmp`, tail at 95 with 100 bytes; no new field semantics were assigned.

**Method correction.** `GoldenLand.exe` was imported into a disposable Ghidra project (base `0x400000`, full analysis). A capstone scan finds only three absolute data immediates in the entire `.text` (all `0x4538e0`), so the image is mostly position-independent and absolute-xref searches are structurally blind. Control: `GlobalDataRefs 0x4538e0` returns 11 references from `FUN_00402c80`; the `items\data\%i.itm` literal returns 0. This supersedes the C168 reading that the literal has "no reference".

**Next.** 1756 locates the `.itm` loader through the image-base-relative addressing pattern, or pivots to the Client row writer that fills `DAT_12110edc` rows.

**Limits.** Static and packaged-file analysis only; no runtime, no product change, no desktop attempt.
<!-- /re-report -->

<!-- re-start {"iteration": 1756, "iteration_id": "Iteration1756", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:10:31.429725+00:00"} -->

<!-- re-report {"iteration": 1756, "iteration_id": "Iteration1756", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "2865427b477b2f9c3cc9d9d2a7874548da62670575e3e4ddf2d644faeba7f86e"} -->
Iteration1756 recovered the packaged semantic vocabulary for item requirements; no product change.

**Source.** `sdb\items\itemdescparts.sdb` holds 53 plain CP1251 templates, read through the existing `sdb_text.walk_sdb` path.

**Requirement templates.** Keys 17–23 are `Требования силы/ловкости/внимания/уровня/телосложения/интеллекта/мудрости: %d` — the game's own seven requirement labels. Neighbouring keys cover slashing/piercing/crushing damage ranges (12–14), action points (15), max distance (16), resistances (30–32), armor class (33), health and energy (34–37), difficulty (38), indestructible (39), durability (40), weight (41), unidentified (42) and material (43).

**Candidate alignment.** The 532 tail carries seven adjacent dwords at `tail[0x38..0x50] = 1,1,1,1,0,0,8`, the same count as the seven requirement templates. This remains a **candidate only**: ordinal adjacency is not proof of meaning and no row writer/reader link exists yet.

**Loader addressing.** The exe shows no call-pop getPC sequence and no LEA that resolves the items literal from any candidate base; only three absolute data immediates exist in `.text`. The loader therefore uses neither mechanism, and the earlier zero-reference finding stays a method artifact rather than evidence about item semantics.

**Next.** 1757 binds the description generator or the Client row writer so the templates join real offsets; the review is due at 1757.

**Limits.** Only packaged templates were read. No item field was assigned a semantic meaning and no eligibility or equipment claim was made. Static analysis only; no runtime, no product change, no desktop attempt.
<!-- /re-report -->

<!-- re-start {"iteration": 1757, "iteration_id": "Iteration1757", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:13:01.727250+00:00"} -->

<!-- re-report {"iteration": 1757, "iteration_id": "Iteration1757", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "eeb079625b31b56eefeb6fb9ff3d6303a0d3920eb977a9a10632393aa4615f01"} -->
Iteration1757 bound the semantics of the seven requirement fields the item predicate checks; no product change.

**Getter identities.** By each getter's own record-field read (not by ordinal adjacency):

| row field | getter | stat | record source |
|---|---|---|---|
| `+0x38` | `0x1201fb10` | level-derived | dword 8 (experience, proxy `+0x70`), clamped `[0,500000]`, reduced 1..99 |
| `+0x3c` | `0x12020620` | Strength | dword 0 (proxy `+0x50`), spec 6 |
| `+0x40` | `0x120205b8` | Constitution | dword 1 (proxy `+0x54`), spec 7 |
| `+0x44` | `0x12020380` | Wisdom | dword 5 (proxy `+0x64`), spec `0xb`, bonus `+0x180` |
| `+0x48` | `0x12020550` | Perception | dword 3 (proxy `+0x5c`), spec 8, bonus `+0x178` |
| `+0x4c` | `0x120204e8` | Dexterity | dword 2 (proxy `+0x58`), spec 9, bonus `+0x174` |
| `+0x50` | `0x12020468` | Intelligence | dword 4 (proxy `+0x60`), spec `0xa`, bonus `+0x17c`, +2 when spec `0x15` ≥ spec `0xa` |

**Independent cross-check.** The seven fields cover exactly the seven stat names in the packaged templates (`itemdescparts` keys 17–23: strength, dexterity, perception, level, constitution, intelligence, wisdom) and no other stat, even though the field order differs from the template order.

**Still unbound.** The `.itm` tail-to-row offset mapping. `tail[0x38..0x50] = 1,1,1,1,0,0,8` remains a candidate base; a shift changes the values, so no requirement value is claimed for item 532.

**Why it stops here.** The remaining link is the host/server-side row writer; the client holds no item tables. Settling it statically needs the host parser and settling it natively needs desktop, which is paused.

**Limits.** Static analysis only; no runtime, no product change, no desktop attempt. Interval review is due.
<!-- /re-report -->

<!-- re-start {"iteration": 1758, "iteration_id": "Iteration1758", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:23:04.762968+00:00"} -->

<!-- re-report {"iteration": 1758, "iteration_id": "Iteration1758", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "f02630936b841206395324c0e1f50545d1360f0c3e991a5d11697017d16d23ea"} -->
Iteration1758 bounded the item table's write set and cleared an old packing assumption; no product change.

**Write set.** `GlobalDataRefs` on `DAT_12110edc` returns 256+ references (truncated) with exactly **two writes**: the constructor `FUN_120c92f8` at `0x120c9407` and the teardown `FUN_120c9554` at `0x120c9934`. Rows therefore cannot arrive through the global pointer; they must go through the table object, whose map sits at `+0x8`.

**Map API.** The template class spans `0x120037c0..0x12003b73`: set/insert `FUN_120037c0` (532 bytes, many callers), get-by-value `0x12003a1c`, slot getters `0x120039d4` and `0x12003a78`. The item lookup `FUN_120a4b24` uses the get-by-value path on `[this+0x8]`.

**Module layout.** Both host modules are ordinary unpacked PEs: Server.dll base `0x14000000`, entry RVA `0x6c943`, normal `.text/.text1/.rdata/.data/.data1/.reloc`; Client.dll base `0x12000000`, entry `0xe841c`. The earlier "server is packed" reading is not supported by the section layout.

**Reference method.** A corrected capstone count finds 2002 absolute memory operands in `GoldenLand.exe` `.text` (563 with data-range displacements), so the exe is not address-blind; only the items literal itself has no absolute reference.

**Next.** 1759 follows the table population edge — callers of `FUN_120037c0` that pass an item id and a row buffer — or the server-side tag-4 parser.

**Limits.** Static only; no runtime, no product change, no desktop attempt. The 256-reference cap leaves the reader set non-exhaustive; the two writes are exhaustive because writes are rare and both are accounted.
<!-- /re-report -->

<!-- re-start {"iteration": 1759, "iteration_id": "Iteration1759", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:25:01.506063+00:00"} -->

<!-- re-report {"iteration": 1759, "iteration_id": "Iteration1759", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "10e541306653adb3eaf0bd7dee8714548144c268d3423ac072a6af4f03ba296e"} -->
Iteration1759 produced bounded negatives on the item-table population edge and corrected an old server-string belief; no product change.

**Population edge not found by the pattern tried.** Scanning for a `DAT_12110edc` read followed within 12 instructions by the map-set `FUN_120037c0` with an `ecx+8` adjustment finds no site. `FUN_120697ec` (event 0x49) only reads the table through `FUN_120a4b24` at `0x12069853`–`0x1206985a` and manages UI selection state at `+0x188`/`+0x18c`/`+0x190`; it does not insert rows.

**Server is readable and virtual-accessor based.** `Server.dll` has normal sections and hundreds of readable strings (835 printable runs in `.data1`), so the earlier "no readable strings" claim is unsupported. An item dump `FUN_14024af0` (`0x14024af0..0x14025108`, 1561 bytes, caller `FUN_1402a2a4`) prints `Items in world: %d`, `TechName: %s (UID:%d)`, `ResName: %s` and further fields, reaching the item/world through virtual slots `+0x44`, `+0x48` and `+0xcc` and reading world fields at `+0x2ab0`, `+0x2680`, `+0x150c`.

**Last start.** 1760 either finds the host→client item-table message and its client-side writer, or hands the interval to the review with the requirement semantics bound but no 532 values.

**Limits.** Static only; no runtime, no product change, no desktop attempt. Both searches were bounded scans, so their negatives are bounded to the patterns tried, not to the whole module.
<!-- /re-report -->

<!-- re-start {"iteration": 1760, "iteration_id": "Iteration1760", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:28:07.882568+00:00"} -->

<!-- re-report {"iteration": 1760, "iteration_id": "Iteration1760", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "91650562f6291c7a1251b9ca1476766ec46de9b2202cc2bb40b95ea9f01ce533"} -->
Iteration1760 closed the interval's static route with bounded negatives; no product change.

**Row-builder scan.** A store-pattern scan for functions writing at least four of `{0x38, 0x3c, 0x40, 0x44, 0x48, 0x4c, 0x50}` on one register found only module-wide aggregates (registers reused across functions), so no row builder is identified by that pattern.

**Client literals.** `Client.dll` contains exactly one item-data literal, `items\res\%s` at file offset `0x10d294`, which formats an ICON path taken from the row. It holds no `items\data` or `.itm` literal, and its `d_info_*` keys include `d_info_items` at `0x107e1c` — consistent with item information arriving as a data-information message rather than a client-side file load.

**Consequence.** The client cannot build row requirement values from packaged `.itm` data; the row content, including the seven requirement fields, is supplied from the host side of the session.

**Interval conclusion.** Requirement semantics are bound (seven fields, getter identity, packaged template set). Requirement values for 532 need the host row or a native observation, and neither is available under the current static-only, desktop-paused conditions.

**Limits.** Static only; no runtime, no product change, no desktop attempt. The write-pattern negative is bounded to the pattern tried. Interval review is due.
<!-- /re-report -->

<!-- re-start {"iteration": 1761, "iteration_id": "Iteration1761", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:36:47.521788+00:00"} -->

<!-- re-report {"iteration": 1761, "iteration_id": "Iteration1761", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "5afbdcb8cefb5a9b5056c09f4d4dcb800dd4ad6749e8ff62bf0340dd71df7f14"} -->
Iteration1761 followed the insert candidate and found a size mismatch that matters; no product change.

**Insert helper.** `FUN_120a481c(this, id)` (`0x120a481c..0x120a48f5`, 218 bytes) returns the existing entry for `id` from the map at `this+8`, or creates one: operator new of **0x2c** bytes at `0x120a489f`, initializer `FUN_120a68a0`, then map set `FUN_120037c0` at `0x120a48d6`. Id `-1` returns null.

**Entry type.** `FUN_120a68a0` initializes a 0x2c-byte object with vtables `0x1212ea98` (`[0]`), `0x1212ea9c` (`[+8]`) and `0x12127eb0` (`[+0x18]`), the id at `+4` and zeros at `+0xc`/`+0x10`/`+0x14`/`+0x1c`/`+0x20`/`+0x24`/`+0x28`.

**Consequence.** That table stores 0x2c-byte objects, so it cannot be the structure whose fields `+0x38..+0x50` the requirement predicate compares. The predicate argument is a different record.

**Call-site shape.** The virtual `+0x58` call at `0x120b2cb0` is made from proxy slot logic with two arguments — `push [edi+esi*2]` (an element of a 16-bit array) and `push [ebp+8]` — so the predicate is invoked with an item/slot identifier plus a record.

**Next.** 1762 identifies the record the predicate actually reads and follows the `[ebp+8]` argument.

**Limits.** Static only; no runtime, no product change, no desktop attempt. The 0x2c object is bound as a table entry type; its role is not yet named.
<!-- /re-report -->

<!-- re-start {"iteration": 1762, "iteration_id": "Iteration1762", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:38:51.896719+00:00"} -->

<!-- re-report {"iteration": 1762, "iteration_id": "Iteration1762", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "88920e3bf82371689115dad4f4f9396a7c05d6b58882945d19c822026a9ad9a9"} -->
Iteration1762 proved the requirement predicate from its own code, including the field order; no product change.

**Predicate identity proven.** `FUN_120b2fb8(proxy, index, actor_id)` takes an index, validates it against the item-table header (count at `DAT_12110edc+0x18`, presence bitmap at `+0x1c`), fetches the template row from the pointer array at `+0x14` (`row = [[+0x14] + index*4]`) and compares seven row fields with the actor's stats. It is therefore an item-requirement check by construction, not a hypothesis.

**Field order (confirmed by the comparison chain).**

| row field | getter | stat |
|---|---|---|
| `+0x38` | `0x1201fb10` | level (experience-derived) |
| `+0x3c` | `0x12020620` | strength |
| `+0x40` | `0x120205b8` | constitution |
| `+0x44` | `0x12020380` | wisdom |
| `+0x48` | `0x12020550` | perception |
| `+0x4c` | `0x120204e8` | dexterity |
| `+0x50` | `0x12020468` | intelligence |

The result agrees independently with iteration1757's getter-identity order.

**Comparison rule.** Each requirement is enforced only when its row field is greater than 1; the check fails when the actor value is below the requirement (`CMP/JC` through `+0x4c`, `CMP/JNC` at `+0x50`). A value of 0 or 1 means "no requirement".

**Consequence.** The 0x2c-byte map object from 1761 is a different object type; the requirement record is the item template row held in the table's pointer array.

**Still open.** How those template rows are populated from `.itm` data — the tail-to-row mapping — so no requirement value is claimed for 532. 1763 finds that writer.

**Limits.** Static only; no runtime, no product change, no desktop attempt. The predicate is a client-side template requirement check and does not itself prove any equip action.
<!-- /re-report -->

<!-- re-start {"iteration": 1763, "iteration_id": "Iteration1763", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:43:17.971721+00:00"} -->

<!-- re-report {"iteration": 1763, "iteration_id": "Iteration1763", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "1b0adb10ee79c50269381237ad1f895ee1eb0040e107f1944e59f1237e395afc"} -->
Iteration1763 searched for the template-array writer and recorded bounded negatives; no product change.

**Vtable.** The item-table service vtable `0x1212e8e8` and its sub-tables `0x1212e8ec`/`0x1212e8f0`/`0x1212e8f4` hold only trivial thunks (`0x120a4dc0`/`0x120a4da0`/`0x120a4d80`/`0x120a4d60`) and purecalls (`0x120a503b`), so the template API is direct-call, not virtual.

**Header writer.** No site loads `[0x12110edc]` and then stores to that same register `+0x14`/`+0x18`/`+0x1c` within 25 instructions, so the header is not filled through the global. A raw count of 795 dword stores to `[reg+0x1c]` makes the offset alone non-discriminating.

**Allocation.** Operator new (`0x12003f58`) is called with `0x30`, `0x38` (twice), `0x40`, `0x48`, `0x84` and `0x88` in the whole module. There is no allocation of the ~0x54+ bytes a requirement-bearing template row needs.

**Consequence.** The template rows the proven predicate reads are not built by a client-side allocation path; they are consistent with host-provided data (a received blob or a host-owned array).

**Unresolved.** The host-to-client transfer and the `.itm` tail-to-row offset mapping that would give item 532 its requirement values.

**Limits.** Static only; no runtime, no product change, no desktop attempt. All negatives are bounded to the scans described. Last start 1764 probes the host-side template dump or hands the interval to the review.
<!-- /re-report -->

<!-- re-start {"iteration": 1764, "iteration_id": "Iteration1764", "cycle_id": "RE-C169", "started_utc": "2026-11-07T05:46:30.214227+00:00"} -->

<!-- re-report {"iteration": 1764, "iteration_id": "Iteration1764", "cycle_id": "RE-C169", "outcome": "research-only", "body_sha256": "5507a5a882b4252ae0509388099b3af0b4adb02c09d535c1dcbc6a1ab4e7a32a"} -->
Iteration1764 bounded the item-loader route; no product change.

**Pak layout.** Each PAK index entry is `{u32 namelen, CP1251 name, u32 usize, u32 data_offset}` with no numeric id field, so a member cannot be addressed by item id through the directory alone.

**Game root.** The authoritative root holds only the paks under `Data\` (engineres, items, levels, magic, music plus `.update.3` variants), `Saves\slotN.sav`, `Screenshots` and `bugreport`. There is no preprocessed item cache the engine could read instead of the paks.

**Literal status.** The full `items\data\%i.itm` literal at VA `0x450820` has no absolute reference and no pointer slot. A loader that parses member names (for example reading a numeric suffix) would need no such literal, and locating it therefore requires a code-shape search that no remaining cycle start can complete.

**Cycle state.** The requirement predicate and its field order are proven; semantics are bound; the template rows are host-provided and their `.itm` values remain unbound, so no requirement value for item 532 is producible under static-only, desktop-paused conditions.

**Review.** The interval review falls due at the 10/10 ceiling; the honest outcome is a close with successor selection.

**Limits.** Static only; no runtime, no product change, no desktop attempt. The literal negative is bounded to absolute references and pointer slots; a name-parsing loader remains unfound, not excluded.
<!-- /re-report -->
