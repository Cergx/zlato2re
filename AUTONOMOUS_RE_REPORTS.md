<!-- re-reports {"cycle_id":"RE-C643","revision":2,"review_baseline":2951,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2946, "iteration_id": "Iteration2946", "cycle_id": "RE-C643", "started_utc": "2026-12-21T17:50:29.028833+00:00"} -->

<!-- re-report {"iteration": 2946, "iteration_id": "Iteration2946", "cycle_id": "RE-C643", "outcome": "partial", "body_sha256": "7c885c05b64db770324b599d461524ac73b3e85a1aa6c437221309b4ea6c4f5b"} -->
RE-C643 r1, iteration 2946: ownership corrected, pre-registration corrected, first native sheet
readouts.

Ownership (operator-authorized): owner.json session_id 01a28f84... -> 01a29631... (pid 10184 kept);
identity re-verified (process ancestry, session:// listing); before/after records and the rationale
in runs/re-c643-ownership/. The input gate was not modified or disabled; no second primary.

Audit reproduced (runs/review-2838-2945/check_variants.py): the recorded v6/v7/v10 predictions were
the worn-only model; the full hero_card adds backpack records (v6/v7 INT 11 via 297, v10 DEX 22/INT 11
via 297+381).

Corrected pre-registration (evidence/rl5-c643-corrected-preregistration-20261221.json): the sixth
value is WISDOM (not luck); three models separated (full card, worn-only, native hypotheses); level-7
discriminator variants v7b-6-L7 / v6b-6-76-L7 built (runs/re-2946/build_variants.py, xp 2100 = T(7)).

Native experiments (disposable copy of the original game, read-only RPM sampler
runs/re-2946/sample_sheet.py; identity via the F5 resave oracle):
- sheet readouts: v7 (8,10,20,14,7,9,11), v6 same, v8 (8,8,20,13,7,9,11), v6b = v7b (8,10,20,14,7,9,11);
- item 76's (11,+2) row changes NONE of the seven displayed attributes at level 7 or 15, while
  item 6's rows do change the sheet (con +2, one more field +1);
- resave sweep of five variants: 76 stays worn at every level (H_b refuted), and the stored pool
  values are identical across variants.
Static proofs: FUN_1400dec0 gate bit semantics (0x02 = phase exactly 1.0, 0x04 = exactly 0.0,
0x08 = packed level range, 0x200 = deny; constants read from Server.dll); the gate's "actor" is the
modifier CONTAINER (container+0x2C/+0x30 level, +0x3C phase); H_a (min level = props[11]) has no
native mechanism; id 11 is requested by one of the seven attribute getters (ids 6..12).

Open: which filter drops the (11,2) row from the displayed attribute; whether the native sheet
includes failing backpack records (one trusted readout says no, an older measurement says yes);
the container phase value at runtime.

Port unchanged. G3 PARTIAL, G4 PARTIAL.
<!-- /re-report -->

<!-- re-start {"iteration": 2947, "iteration_id": "Iteration2947", "cycle_id": "RE-C643", "started_utc": "2026-12-21T19:02:12.628055+00:00"} -->

<!-- re-report {"iteration": 2947, "iteration_id": "Iteration2947", "cycle_id": "RE-C643", "outcome": "partial", "body_sha256": "553b25e71a114f52abfb1e02bf437c52a52ce8c42ffe85129fc582fbffa2c3c9"} -->
RE-C643 r1, iteration 2947: the 0x08 row gate ported to its native level-range semantics.

Static proof (Ghidra + full disassembly): FUN_1400dec0 tests row flags bit 0x08 and compares
container+0x2C/+0x30 (level/sub-level) against the packed row nibbles - min_level=(f3>>8)&0xf,
min_sub=f3&0xf, max_level=(f3>>24)&0xf, max_sub=(f3>>16)&0xf; at the min edge sub > min_sub
denies, at the max edge sub < max_sub denies. The gate object is the modifier container
(FUN_14007fb0 passes it as ecx; FUN_14007e20 copies the 0x47-dword sheet record to this+0x50 and
calls vtable+0x10(this+0x40) to rebuild rows). Bits 0x02/0x04 were already exact phase
equalities (1.0/0.0, constants verified in Server.dll).

Port defect: replay/effect_rows._row_gate modelled bit 0x08 as an hour/minute window.
Fix: _row_gate compares level/sublevel; hour/minute renamed to level/sublevel in
effect_totals, effective_stats, modifier_value, combined_totals and active_totals; callers pass
the hero level (hero_card: the derived level; input_play/skirmish_ui: the saved sheet level;
sub-level is the documented unknown 0). Tests updated to the native semantics (red under the old
code: e.g. level 8 with sub-level 15 must deny, the hour model admitted it).

Verification: tests/test_effect_rows.py 35 OK; the four previously failing
test_skirmish_viewer_path tests pass; test_hero_card 17 OK; test_save_corpus 25 OK; compileall and
imports OK.

Also in this iteration: the native container scan found no sheet record while the sheet window is
not drawn; the proxy's modifier container is empty when nothing is selected. Port row-gate fix
delivered; the item-76 row filter question remains open. G3 PARTIAL, G4 PARTIAL.
<!-- /re-report -->

<!-- re-start {"iteration": 2948, "iteration_id": "Iteration2948", "cycle_id": "RE-C643", "started_utc": "2026-12-21T19:43:51.274458+00:00"} -->

<!-- re-report {"iteration": 2948, "iteration_id": "Iteration2948", "cycle_id": "RE-C643", "outcome": "research-only", "body_sha256": "195c89f2fc931b459bdf8b12bf82f9de13b06a0c02b7dd8c47c37346e71f9218"} -->
RE-C643 r1, iteration 2948: research boundary recorded (late-durable-start disclosed).

Late-recorded start: the FindVtableSlots attempt and the caller-chain read in this
iteration ran before the durable begin; the begin was recorded afterwards and this body
discloses it. No work followed a refused begin.

Work: attempted to bind the sheet class vtable - FindVtableSlots takes two slot offsets
(the one-argument call failed), and the attribute getter appears in no data vtable; the
caller chain shows the sheet object flows from callers, with no static global anchor.

Boundary (evidence/rl5-c643-research-boundary-20261221.json): proven gate semantics and
native readouts; excluded H_a, H_b and the phase gate on the 0x41 wisdom row; missing
data - a reproducible character-window draw, the sheet class vtable, the container phase
value, and a discriminating native readout of LIFE/ENERGY/AP/capacity. The delivered port
change is the 0x08 gate fix (6252a1a9d4). No new port change in this iteration.
<!-- /re-report -->

<!-- re-start {"iteration": 2949, "iteration_id": "Iteration2949", "cycle_id": "RE-C643", "started_utc": "2026-12-21T19:53:40.497496+00:00"} -->

<!-- re-report {"iteration": 2949, "iteration_id": "Iteration2949", "cycle_id": "RE-C643", "outcome": "completed", "body_sha256": "63c407fd8143d190a73f40f6d412ab1a79ff8e513df0023f8d64d1400bd8aa0f"} -->
RE-C643 r1 corrective pass, iteration 2949.

Independent finding reproduced: reading 0x1400df06..0x1400df4a with AT&T operand
order, the 0x08 edges were inverted in the port (at level == min it denied when
sublevel > min_sub; at level == max when sublevel < max_sub). An exact emulation
of the native snippet gives 7680 mismatches of 20480 for min_sub/max_sub/sublevel
0..15 and level 9..13 at min_level 10 / max_level 12; native allows (10,1) and
refuses (12,1), the port the opposite.

Product: effect_rows._row_gate edges corrected to the lexicographic range
(n1,n0) <= (A,B) <= (n3,n2); the edge tests now pin the native direction (they
failed on the old code). After the fix: 0 mismatches over the full 16^6 domain
and exact equivalence to the lexicographic check. hero_effective.py already had
the correct edges. The save view's sheet-level passing was reverted to the
explicit unknown 0,0: container +0x2C/+0x30 are person-sheet record fields
(copied by FUN_14007e20); one constructor writes +0x2C from a parameter, and no
producer binds them to the hero level.

Real data: all 1848 packaged item templates and the fixture saves carry no 0x08
row, so the fix changes no real-data outcome; it corrects a proven-wrong
predicate. Evidence: evidence/rl5-c643-corrective-0x08-20261222.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2950, "iteration_id": "Iteration2950", "cycle_id": "RE-C643", "started_utc": "2026-12-21T21:14:40.070029+00:00"} -->

<!-- re-report {"iteration": 2950, "iteration_id": "Iteration2950", "cycle_id": "RE-C643", "outcome": "completed", "body_sha256": "7a56d1d818d9de530b33a02c646f83f4fa0a902af99967d0f1554895b9180397"} -->
RE-C643 follow-up, iteration 2950 (late-durable-start disclosed: the edits and
the first verification run preceded the durable begin).

Review finding accepted: the revert of the unproven hero-level passing covered
only hero_card.py. The four remaining sites now pass the explicit unknown
container words (level=0, sublevel=0): input_play.py read_save_state (945),
open_saved_owner_items (3463), run_demo_cast (5043) and skirmish_ui.py
_tick_demo_effects (1417). The equipment requirement gate still receives the
hero level - the proven requirement rules are unchanged.

Discriminating control added to test_training_per_entry_cast_chain: a crafted
0x08 record with the packed range [0..0] applies at level 0 and is refused at
any nonzero level; the test asserts the published demo totals equal the
level-0 convention and that the conventions differ. Red proof: a narrow
reintroduction forwarding the hero level gave {19: 0} != {19: 5}; after
restore the test passes (41 s). test_effect_rows OK; the earlier full viewer
run had only the vacuous control failing, the other 79 tests OK.

The review's spell fact (no 0x08 in 144 rows of 97 spells) is recorded; further
research of the bit is deferred per the instruction.
<!-- /re-report -->

<!-- re-start {"iteration": 2951, "iteration_id": "Iteration2951", "cycle_id": "RE-C643", "started_utc": "2026-12-21T21:53:43.273913+00:00"} -->

<!-- re-report {"iteration": 2951, "iteration_id": "Iteration2951", "cycle_id": "RE-C643", "outcome": "completed", "body_sha256": "cab28a20194a3bdf2e6c371c0b762fef67b7f991b9647e5d2d1a3c789b1ea27b"} -->
RE-C643 audit, iteration 2951.

Audit reproduced: the five runs/re-2946/resave-*.sav are byte-identical to
their variant inputs (locally: resave-v6b == v6b, resave-v7b == v7b by
SHA-256), so the 2946 resave sweep read the variants themselves and its
conclusions ("76 stays worn at every level", "pool values identical across
variants") describe the inputs, not the native.

Discriminating native experiment (disposable runtime, pid 18504): variant A
(v6b) staged at slot8, loaded through the picker (page II row2, header time
07:48 21.12.2026), load confirmed by the native sheet readout (8,10,20,14,7,9,11)
with level 7 / xp 2100. F5 with the sheet open wrote nothing (swallowed).
F5 with the sheet closed wrote ONLY slot0.sav. Then slot8 was replaced by B
(worn 6 moved to the bag, life 111, xp 2999): the next F5 wrote slot0 again
with worn [(15,6)], life 48, xp 2100 - none of B's markers; slot8 untouched.

Conclusion: F5 quick-saves to game/Saves/slot0.sav and the content is the
loaded in-memory hero, never a re-read of a slot file. The previous resaves
are input copies; H_b is unresolved again (its refutation is void). Side fact:
the native wear gate relocated item 76 from worn to the bag at load (raw
groups in the quicksave). No further 0x08 research (deferred).

Cleanup: WM_CLOSE, processes exited; disposable.reset baseline_hashes_match
true (the launcher job was killed by its 120 s background deadline, so its own
cleanup did not run - the reset was done manually). No port change, no push.
<!-- /re-report -->

<!-- re-start {"iteration": 2952, "iteration_id": "Iteration2952", "cycle_id": "RE-C643", "started_utc": "2026-12-21T22:40:05.882506+00:00"} -->

<!-- re-report {"iteration": 2952, "iteration_id": "Iteration2952", "cycle_id": "RE-C643", "outcome": "completed", "body_sha256": "b4bd26ddcb2b2cdd48de3bd32da78375098dee3d073df89ec29d36a2aca8770c"} -->
RE-C643 r2, iteration 2952 (bundled placement leg).

V1-V7 ran through the proven F5 oracle (fresh picker load per cell, sheet
LEVEL confirmed on the frame, F5 only with the sheet closed, slot0 sha256
checked to change relative to its state immediately before each press, every
resave differing from its variant input). All seven cells are valid:
V1 L18 -> 6 worn/76 bag; V2 L19 -> both worn; V3 76-only L7 -> 76 bag;
V4 [76,6] L7 -> 76 bag, 6 worn; V5 A again -> [6], 76 bag (2951 repeated);
V6 L7 attention 20 -> 76 bag; V7 6-only L6 -> 6 bag.

The class-15 placement rule binds as MINIMUM HERO LEVEL = props[11]
(76 threshold 19, 6 threshold 7); the attention rival is refuted by V2, V6
and V7; alone/order/pair do not change it. The fenced relocation fix landed in
the same start: item_stats exposes min_level from the ONE parser, hero_card's
group gate has an explicit class-15 branch, save_reader supplies
xp_to_level(core['xp']). Acceptance: the new control is RED under a narrow
reintroduction (set() != {76}) and green after; test_hero_card 18 OK,
test_item_stats 7 OK, test_save_corpus 25 OK; load_hero_inventory(A) now worn
[6] with 76 bagged, hero_card(A) unchanged, slot1 L20 keeps both.

The sheet observations (bagged rows absent, worn 76 gives wisdom 9) are
recorded for the contingent effect leg (start 2953). The game session is held.
<!-- /re-report -->

<!-- re-start {"iteration": 2953, "iteration_id": "Iteration2953", "cycle_id": "RE-C643", "started_utc": "2026-12-21T23:02:54.183707+00:00"} -->

<!-- re-report {"iteration": 2953, "iteration_id": "Iteration2953", "cycle_id": "RE-C643", "outcome": "completed", "body_sha256": "ee1b26e3b76763aca9e48380a105a7974b187f19d7223d09830985114eb2f4c2"} -->
RE-C643 r2, iteration 2953 (contingent effect leg).

Pre-registered E1/E2/E3 in runs/re-2952/preregistration-effect-leg-2953.json
before any load, joining the retained contradictions (2797 bagged-297
contributes; 2800 multi-fail worn-only; 2951 L7 bagged 76 absent while the port
applies it). Each variant was loaded in the held proven session and the native
sheet sampled.

Results (native display order): E2 (displayed con 12): no 297 int+2 and no 76
wisdom+2 - repeated as a fresh load with the same result, so the 2797 point did
not reproduce. E1 (L20, 76 bagged): no wisdom effect even at level 20 - the
level term does not reach bagged 76. E3 (displayed con 3): no effects (the 2800
control).

The simple rule "sheet effects come only from records that stay worn after the
placement gate" fits every r2 cell, but one retained point contradicts it, so it
is NOT exactly bound: the effect path of hero_card is unchanged and the boundary
is recorded with the contradiction joined. Product divergence on A stays
measured: port (8,10,22,14,11,9,11) vs native (8,10,20,14,9,7,11). E4-con13 was
crafted but not loaded (non-discriminating). The session was closed and the
disposable tree reset (baseline_hashes_match true).
<!-- /re-report -->
