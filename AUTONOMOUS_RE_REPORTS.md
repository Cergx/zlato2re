<!-- re-reports {"cycle_id":"RE-C643","revision":1,"review_baseline":2945,"N":6} -->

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
