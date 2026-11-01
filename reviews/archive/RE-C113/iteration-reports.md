<!-- re-reports {"cycle_id":"RE-C113","revision":3,"review_baseline":1505,"N":3} -->

# Active autonomous RE iteration reports

C113 r3/G2/N3 (descriptor-anchored), original baseline 1499, review baseline 1505; counted 6/10 (1500-1505), interval 0/3, next 1506/review by 1508, hard 10. Prior C112 inputs archived BEFORE the genuine-cycle initialization: final r3 plan `reviews/archive/RE-C112/task-plan-r3.md`, ALL EIGHT reports `reviews/archive/RE-C112/iteration-reports.md`, closure `reviews/archive/RE-C112/closure.json`. C113 r1 inputs archived BEFORE the r2 same-cycle revision: superseded r1 plan `reviews/archive/RE-C113/task-plan-r1.md`, pre-revision reports `reviews/archive/RE-C113/iteration-reports-before-r2.md`, disposition `reviews/archive/RE-C113/revision1-closure.json` (cycle_closed:false). C113 r2 inputs archived BEFORE this same-cycle revision: superseded r2 plan `reviews/archive/RE-C113/task-plan-r2.md`, pre-revision reports `reviews/archive/RE-C113/iteration-reports-before-r3.md`, disposition `reviews/archive/RE-C113/revision2-closure.json` (cycle_closed:false).
C112 CLOSED PARTIAL finalr3 at 8/10, acceptance_met:false (r1: 1492 chain dispatcher/key-setter with no reader-path modifier, 1493 stored-47 keyed family with exact framing, 1494 tag table/xrefs plus prev_insn_end_ok correction; r2: 1495 five-record layout plus serialized server pointers with the immediate route honestly closed, 1496 dispatcher/branch/writer chain bound, 1497 writer bounds with container clears as support; r3: 1498 delegation correction with no stride arithmetic and 41 virtual calls, 1499 class-id decode with six stride-20 sites, the 0x14047438 allocation shape and the 0x14058032 different-layout guard; class-65 writer VA unbound; zero product change; zero defects; two ceiling starts unused). No r4.
Review: reviews/review-RE-C112-r3.md.
Archives/closure/reporter inputs: reviews/archive/RE-C112/.
Recovery: reviews/transitions/RE-C112-to-RE-C113.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C112-to-RE-C113.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1499 preserving 1492-1499/1411/history/136 lessons/all accounting, activates, then ONE verified existing @task C112 report with fresh parent-clock UTC/unique complete result/ack BEFORE 1500. No reviewer activation/dispatch.
C111 CLOSED PARTIAL finalr1 at 2/10, acceptance_met:false (bounded INT3 watch built, silent patch failure exposed by readback, patch fixed with VirtualProtectEx plus buffer, driven run froze with WOW64 re-arm/single-step missing so zero hits are harness non-evidence; static chain writer/caller/lookup/label stands; formatter site unbound; zero product change; zero defects; eight ceiling starts unused). No r2.
Review: reviews/review-RE-C111-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C111/.
Recovery: reviews/transitions/RE-C111-to-RE-C112.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C111-to-RE-C112.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1491 preserving 1490-1491/1411/history/136 lessons/all accounting, activates, then ONE verified existing @task C111 report with fresh parent-clock UTC/unique complete result/ack BEFORE 1492. No reviewer activation/dispatch.
C110 CLOSED PARTIAL finalr2 at 5/10, acceptance_met:false (reader writes base sheet at `0x1209D794` with no transform; raw label scan inconclusive with failed control; decompressed resolver anchors the label row at `sdb\\user_interface.sdb` 0x10c with passing control; one coherent caller `0x1209C29B` with two artefacts dispositioned; its callee `0x1203F6C8` is an id-keyed registry lookup over `+0xbc`/`+0xc4` with entry key `+0x98`, not a text formatter — format site unbound; zero product change; zero defects; five ceiling starts unused). Prior revision1 closure remains cycle_closed:false.
Review: reviews/review-RE-C110-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C110/.
Recovery: reviews/transitions/RE-C110-to-RE-C111.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C110-to-RE-C111.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1489 preserving 1485-1489/1411/history/136 lessons/all accounting, activates, then ONE verified existing @task C110 report with fresh parent-clock UTC/unique complete result/ack BEFORE 1490. No reviewer activation/dispatch.

<!-- re-start {"iteration": 1500, "iteration_id": "Iteration1500", "cycle_id": "RE-C113", "started_utc": "2026-11-01T18:13:03.809148+00:00"} -->

<!-- re-report {"iteration": 1500, "iteration_id": "Iteration1500", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "411b8a07059e1f94b29c0922c261ff2f2c3f4085c9fd9fa3761663e8898b5f82"} -->
# Iteration 1500 — RE-C113 r1: byte-aligned scan corrects the family

Outcome: COMPLETED (21 records, not 9; prior counts superseded; no product
change).

## Supersession

1493 and 1495 reported **9** class-65 records in slot1's hero body (and five
consecutive at 27240-27320). Those scans walked the body on a dword grid. The
hero body begins at payload offset **859,915**, which is not 4-aligned, and the
records sit inside variable-length serialized structures — so the dword grid
missed members. A scan at **every byte offset** (`dword[p] == -1`,
`dword[p+0xc] == 65`, `dword[p+0x10] == 0`) finds **21**.

## The 21 records

| run | offsets |
|---|---|
| 5 at stride 20 | 27240, 27260, 27280, 27300, 27320 |
| 5 at stride 20 | 31697, 31717, 31737, 31757, 31777 |
| 2 | 33687, 33707 |
| 2 | 33943, 33963 |
| 2 | 51183, 51203 |
| singleton | 4856, 11940, 28912, 29168, 44647 |

Gaps are not uniform multiples of 20 (7084, 15300, 20×4, 1592, 2529, …), so the
family is **not one array** — it appears inside several variable-length
serialized structures.

## New fact

The value 47 occurs **twice with different keys**: `(27280, 47, 25)` and
`(31757, 47, 20)`. The second field is therefore not a unique per-value key, and
the earlier reading "Слава is entry 25" does not hold.
<!-- /re-report -->

<!-- re-start {"iteration": 1501, "iteration_id": "Iteration1501", "cycle_id": "RE-C113", "started_utc": "2026-11-01T18:16:25.510239+00:00"} -->

<!-- re-report {"iteration": 1501, "iteration_id": "Iteration1501", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "036d21e0189cdd9915042e4be0dbf0ae9832eb2b4ec775fa3ded379ab5eafcd3"} -->
# Iteration 1501 — RE-C113 r1: entry grammar and owner blocks

Outcome: COMPLETED (grammar derived, nine owner blocks verified; no product
change).

## Grammar

| element | layout |
|---|---|
| entry | `[id][value][key][class][0]` — 20 bytes, class in 1..512, tail 0 |
| owner header | `[owner_id][1][100][0][0]` — 20 bytes before each block |

Method: walk every maximal stride-20 run where `dword[p+0x10] == 0` and
`1 <= dword[p+0xc] <= 512`, keep runs of at least three, then read the 20 bytes
before each run as its header.

## Blocks in slot1's hero body

| start | n | owner | classes |
|---|---|---|---|
| 4836 | 3 | 10246 | 65, 129 |
| 27220 | 6 | 10247 | 65, 129 |
| 27536 | 3 | 10247 | 65 |
| 29128 | 4 | 10247 | 65, 68, 129 |
| 31657 | 9 | 10251 | 11, 65, 129 |
| 33667 | 3 | 10254 | 65 |
| 33923 | 4 | 10254 | 65, 129 |
| 50879 | 3 | 10254 | 65 |
| 51143 | 5 | 10255 | 11, 65, 129 |

Worked example, stream 31657…31817:

```
8  31    3  129
-1 23   11  129
-1 42   20   65
-1 43   20   65
-1 46   20   65
-1 47   20   65
-1 44   20   65
-1 22  -10  129
-1 1125  9   11
```

## Reading

The body is a set of **per-owner entry lists** keyed by world object id
(10246–10255, ten consecutive ids). The displayed reputation 47 sits in owner
10251's list as `(-1, 47, 20, class 65)`, while the sheet value 51 appears as a
**class-129** entry in other owners' lists — so 51 and 47 are distinct entries in
one grammar, not two views of a single field.

Unknown: what the owner ids denote (hero object, party members, carried items),
what classes 11/65/68/129 mean, and what the key field indexes.
<!-- /re-report -->

<!-- re-start {"iteration": 1502, "iteration_id": "Iteration1502", "cycle_id": "RE-C113", "started_utc": "2026-11-01T18:19:12.935620+00:00"} -->

<!-- re-report {"iteration": 1502, "iteration_id": "Iteration1502", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "5db01d89807c2638be7ad8e333543873054e5f2541e56eb7b4a3dbc1fd2fc97c"} -->
# Iteration 1502 — RE-C113 r1: 196-byte blocks

Outcome: COMPLETED (the hero body is a 196-byte block array; 1501's framing
corrected; no product change).

## Supersession

1501 read `[owner_id][1][100][0][0]` as a header introducing an entry list. The
same 20 bytes are the **start of a 196-byte object block**, and the entry lists
live inside those blocks.

## Evidence

Dword-aligned scan for `[v][n][100][0][0]` with `10240 <= v <= 10265` finds
**131** headers, and consecutive headers are spaced **exactly 196 bytes** in 107
of 130 gaps:

| gap | count |
|---|---|
| 196 | 107 |
| 236 | 10 |
| 216 | 6 |
| 256 | 2 |
| 316 | 2 |
| 204 / 452 / 648 | 1 each |

Field two is count-like, not the constant 1 seen in the examples: 1 ×72, 50 ×24,
2 ×14, 3 ×3, 20 ×3, 6 ×2, 5 ×2, 10 ×2. Object ids are 10246 (124) and 10247 (7).

First headers: `(2032, 10246, 64846)`, `(2228, 10246, 50)`, `(2424, 10246, 1)`,
`(2620, 10246, 1)`, `(2816, 10246, 50)`, `(3012, 10246, 3)`,
`(3208, 10246, 3)`, `(3404, 10246, 1)`.

**Flagged, not smoothed:** the first header's second field is 64,846, not a small
count, so the field is not purely a count — its meaning is unexplained.

## Reading

The hero body is a 196-byte-block array (exact dominant stride), each block
starting `[object_id][count-ish][100][0][0]`; the 20-byte entry lists sit inside
these blocks. 1501's "owner list" framing was one level too low.
<!-- /re-report -->

<!-- re-start {"iteration": 1503, "iteration_id": "Iteration1503", "cycle_id": "RE-C113", "started_utc": "2026-11-01T18:29:38.114102+00:00"} -->

<!-- re-report {"iteration": 1503, "iteration_id": "Iteration1503", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "3ae1ad98b395c405fdf0fa809ba117e85b0a7ec0cc2f407871a2d694a7eca60b"} -->
# Iteration 1503 — RE-C113 r2: block interior

Outcome: COMPLETED (adjacency verified, header count corrected, entry lists are a
minority payload; no product change).

## Supersession (1502)

1502 reported 131 headers and read the entry lists as living inside 196-byte
blocks. Under a **byte-aligned** scan there are **227** headers — the same
alignment trap as 1500, because the body origin is not 4-aligned.

## Adjacency

All nine entry runs are preceded by a header at exactly −20:

| run | header at −20 |
|---|---|
| 4836 | `(10246, …)` |
| 27220 | `(10247, 1, 100, 0, 0)` |
| 27536 | `(10247, …)` |
| 29128 | `(10247, …)` |
| 31657 | `(10251, 1, 100, 0, 0)` |
| 33667 | `(10254, …)` |
| 33923 | `(10254, …)` |
| 50879 | `(10254, …)` |
| 51143 | `(10255, …)` |

31637 is `1 mod 4`, which is exactly why the dword-aligned scan could not see that
header.

Only **26 of 227** headers are followed by an entry list at +20. The rest lead
into structured payloads, e.g. `(0, 0, 8, 672291336, 5)`, `(3, 200, 1065353216,
2356, 1788)`, `(302, 2079, 303, 2368, 541)`, `(10204, 507604880, 10205, 2369,
554)` — item-like numeric tuples.

## Grammar

```
block = [object_id][n][100][0][0]   (20 B header)
      + variable payload            (begins with a 20-byte entry list in 26/227 cases)
```
<!-- /re-report -->

<!-- re-start {"iteration": 1504, "iteration_id": "Iteration1504", "cycle_id": "RE-C113", "started_utc": "2026-11-01T18:33:23.834691+00:00"} -->

<!-- re-report {"iteration": 1504, "iteration_id": "Iteration1504", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "b286b59f4eb7e8e55b05b217cae4560914ad97ec65931f9d332e8dc81bcee1bc"} -->
# Iteration 1504 — RE-C113 r2: field two and the block tail

Outcome: COMPLETED (field two is not an entry count; tails point at named
descriptors; two hex conversions corrected; no product change).

## Corrections to 1495

| value | recorded then | correct |
|---|---|---|
| 336142920 | 0x14091F48 | **0x14092248** |
| 490994320 | 0x1D43A9F0 | **0x1D43FA90** |

The values were read correctly; the hand conversion was wrong.

## Field two is not a count

26 blocks lead into an entry list. Field two is `1` in 25 of them (one block has
`4`), while the entry counts are 3, 2, 1, 2, 6, 3, 2, 2, 4, 1, 1, 9, 1, 2, 1, 3,
4, 1, 2, 1, 1, 1, 1, 2, 3, 5. So it is not an entry count.

## The tail names a resource

In 21 of 26 blocks the dword after the entry list is `0x14092248`. At that VA in
Server.dll (raw 549,448) the dword is `0x1404F960`, and the bytes at +4 are
`77 70 6e 5f 67 75 6e 00` = **`wpn_gun`**. The tail therefore points at a static
descriptor carrying an inline resource name — a weapon class.

Five blocks parse to small integers instead (`0x2E`, `0x18`, `0x1`, `0x2D`,
`0x0`), so the terminator shape is not uniform. That includes the block whose
nine-entry list holds the reputation entries — its descriptor name is not yet
resolved.
<!-- /re-report -->

<!-- re-start {"iteration": 1505, "iteration_id": "Iteration1505", "cycle_id": "RE-C113", "started_utc": "2026-11-01T18:37:48.275327+00:00"} -->

<!-- re-report {"iteration": 1505, "iteration_id": "Iteration1505", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "2fd76d95d12c1317180adadebd3250c3017e6b853aa7a964d7531d9caf406ec8"} -->
# Iteration 1505 — RE-C113 r2: block grammar closed

Outcome: COMPLETED (grammar verified on 129 of 131 blocks; the array is one class,
`wpn_gun`; no product change).

## Name pointers

134 occurrences of a descriptor pointer in the hero body — **all** resolve to the
same name. At `0x14092248` (Server.dll raw 549,448) the dword is `0x1404F960` and
the inline name at +4 is `wpn_gun`.

## Grammar

```
block = [id][n][100][0][0]         20 B header
      + 1 dword                    at +20
      + k × 20-byte entries        k = 0..6
      + name pointer               at 24 + 20k
```

**129 of 131 blocks** satisfy this. Two do not (`26760`, `29108`) and are recorded
as exceptions.

Entry-count distribution: k=0 → 108 blocks, k=1 → 6, k=2 → 11, k=3 → 2, k=6 → 2.

Sample block at 2228: `[10246, 50, 100, 0, 0, 0, 336142920, 490994320, 25, 40]` —
header, one zero dword at +20, then the name pointer.

## Identity

Every block in the aligned array points at the same descriptor, so the array is a
**single-class item inventory** and `10246`/`10247` are instance ids, not object
types.

Consequence: the 20-byte entry lists (classes 11/65/68/129) are **per-item
properties inside an item block**, not global reputation tables — consistent with
the reputation entry `47` appearing inside one item's property list.
<!-- /re-report -->

<!-- re-start {"iteration": 1506, "iteration_id": "Iteration1506", "cycle_id": "RE-C113", "started_utc": "2026-11-01T19:02:34.378326+00:00"} -->

<!-- re-report {"iteration": 1506, "iteration_id": "Iteration1506", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "e4cc234f952c712e98c17704e643f72feac0443242b2da3c33b57a9a07c8e2af"} -->
# Iteration 1506 — RE-C113 r3: class binding and the 1499 join

Outcome: COMPLETED (descriptor bound to its constructors; the 20-byte entry array
from 1499 is this class's array; no product change).

## The descriptor

`0x14092248` holds `0x1404F960` and the inline name `wpn_gun` at +4.
`0x1404F960` is **code**, not a vtable — a deleting destructor:

```
push ebx; mov ebx,ecx; mov ecx,ebx; call 0x1404F858
test al,1; je ...; push ebx; call 0x1400579C (free); pop ecx; pop ebx; ret 4
```

Two xrefs, both constructors stamping the class object into `instance+0`:
`0x1404F81C mov [ecx], 0x14092248` and `0x1404F88F mov [edx], 0x14092248`.

## Instance layout

Constructor `0x1404F81C` sets `+0` = class object and `+0xa8` = −1, and zeroes
`+0x54, +0x58, +0x5C, +0x64, +0x68, +0x6C, +0x70, +0x74, +0x78, +0x7C, +0xBC`.

## Join with 1499

`0x14047438` computes `count*20`, allocates, stores the pointer at `[obj+0x7c]`,
the count at `[obj+0x78]`, then zeroes the array. The `wpn_gun` constructor zeroes
**exactly +0x78 and +0x7C** — so the stride-20 array from 1499 **is this class's
entry array**. The 20-byte `[id][value][key][class][0]` records are an instance's
entries, and 65/129 are entry types inside it.

## Copy mapping (`0x1404F7BC`)

| instance | serialized |
|---|---|
| +0xc | +0xc |
| +0x78 | +0x20 |
| +0x7c | +0x24 |
| +0xac | +8 |
| +0xa4 | +0 |
| +0xbc | +0x1c |
| +0xb8 | +0x18 |
| +0xb4 | +0x14 |
| +0xb0 | +0x10 |
| +0xa8 | +4 |

The count/pointer pair mapping to serialized +0x20/+0x24 is consistent with the
save block layout established in 1505.
<!-- /re-report -->

<!-- re-start {"iteration": 1507, "iteration_id": "Iteration1507", "cycle_id": "RE-C113", "started_utc": "2026-11-01T19:04:51.935882+00:00"} -->

<!-- re-report {"iteration": 1507, "iteration_id": "Iteration1507", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "d83c0f1f9591e9512756cf7e241ed46b8d0a53fba495b6b699067705e3a0966f"} -->
# Iteration 1507 — RE-C113 r3: array maintenance and a failed control

Outcome: COMPLETED (allocation site characterised; a scan recorded as inconclusive
because its control failed; no product change).

## `0x14047438` is array maintenance, not a separate function

There is **no** `call 0x14047438` anywhere and **no** data dword equal to it, so it
is reached by fall-through inside a larger routine. The surrounding code is the
class's assign/copy path:

```
mov ebp,[obj+0x7c]; test ebp,ebp; je …
call [edx+8]                      ; free the old array
mov [edx+0x7c],0
mov [ebp+0x78],esi                ; set the count
lea ebp,[esi+esi*4]               ; count*5
lea eax,[ebp+ebp]; add eax,eax    ; count*20
call [edx+4]                      ; allocate
mov [edx+0x7c],eax                ; store the pointer
rep stosd                         ; zero the array
…                                 ; 20-byte-stride copy from [esi+ebp*4+4]
```

Entries are copied **verbatim**, so no class-id logic lives here.

## Inconclusive scan (control failed)

Looking for `cmp [reg+0xc], 0x41 / 0x81 / 0x44 / 0xb` to find entry-class
dispatch returns 0 hits — but a generic control for `cmp [reg+0xc], <any imm>`
**also returns 0 across the whole Server.dll**, while 19 `cmp` instructions do
touch `[reg+0xc]` against register operands.

Verdict: **inconclusive**, not a negative. The matcher never fires in this binary,
so the absence says nothing about how entry classes are dispatched.
<!-- /re-report -->

<!-- re-start {"iteration": 1508, "iteration_id": "Iteration1508", "cycle_id": "RE-C113", "started_utc": "2026-11-01T19:09:58.272084+00:00"} -->

<!-- re-report {"iteration": 1508, "iteration_id": "Iteration1508", "cycle_id": "RE-C113", "outcome": "completed", "body_sha256": "5f4f5e1d17fbaeb92767db44e0f3818b2059c9d50ff76679977842477935f269"} -->
# Iteration 1508 — RE-C113 r3: destructor and item registry

Outcome: COMPLETED (the class is an item resolved by UID from `g_pItemTechName`;
no product change).

## Destructor chain

Descriptor dword0 `0x1404F960` calls `0x1404F858` (real body), then frees and
`ret 4`.

Body at `0x1404F88F` onward:

```
mov [edx], 0x14092248                  stamp the class object
mov ecx,[0x14088DFC]
push 0x104; push buf; push [edx+0xa8]  resolve the resource by UID at instance+0xa8
call [ebx+0x28]
…
push [eax+0xa8]; push 0x14092260
call 0x1400607C                        failure path
call 0x1406BF2A                        log
…                                      free [obj+0x7c] (the entry array)
```

## Strings

| VA | text |
|---|---|
| `0x1409224C` | `wpn_gun` |
| `0x14092260` | `Erasing item: Item was not found in g_pItemTechName. Resource UID = %i` |

## Semantics

The class is an **item**. Its resource is identified by a UID at instance `+0xa8`
and resolved from the registry **`g_pItemTechName`**. The save block's header and
its entry array therefore belong to an item instance, so the stored 47 is a
property of an item obtained by resource UID.
<!-- /re-report -->
