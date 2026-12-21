<!-- re-reports {"cycle_id":"RE-C639","revision":2,"review_baseline":2913,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2908, "iteration_id": "Iteration2908", "cycle_id": "RE-C639", "started_utc": "2026-12-21T15:44:13.046534+00:00"} -->

<!-- re-report {"iteration": 2908, "iteration_id": "Iteration2908", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "321e2b9df9dc91e3e0ccc3575c17848ba4a966a9a370bb96ce0cc596308c9141"} -->
Appender re-verified by my own re-read of runs/re-2904-ghidra.log: FUN_14050dd0 accesses the container through its ARGUMENT param_1 (= owner this+0x40) - line 95 reads param_1+8 (count), 101 indexes the byte table param_1+0xc, 120 calls FUN_14058654(param_1, count+10) to grow, 122 writes param_1+0xc, 124 reads param_1+4 (base). The appender bind stands; my 2904 "never touches the container" is WITHDRAWN (the grep searched 0x44/0x48/0x4c on this, but the code is relative to the passed pointer). Limits: the downstream requirement/level predicate is still unbound; the 30->20 composition unexplained. No port change. evidence/rl5-c639-appender-reverified-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2909, "iteration_id": "Iteration2909", "cycle_id": "RE-C639", "started_utc": "2026-12-21T15:45:31.440385+00:00"} -->

<!-- re-report {"iteration": 2909, "iteration_id": "Iteration2909", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "d070b45b02456bd9cd59ef87ad8241f8db4dda590ca85d9d897143aee0d91c1f"} -->
Group-requirement rival tested: the port's displayed constitution (index 1) is CONSTANT 12 on the L10/L15/L18/L19 saves yet the native applies ref 76 only from level 19 - so a level-independent group requirement cannot explain the per-record level thresholds; the level itself must enter the rule. L4 reads 10, the L1 save 13 (its level field reads 4 - a different source save). Verdict: group-requirement rival REFUTED for ref 76; surviving rivals include a per-record minimum LEVEL (never refuted). Limits: displayed con approximated by effective index 1; 30->20 composition unexplained. No port change. evidence/rl5-c639-group-requirement-refuted-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2910, "iteration_id": "Iteration2910", "cycle_id": "RE-C639", "started_utc": "2026-12-21T15:47:09.159517+00:00"} -->

<!-- re-report {"iteration": 2910, "iteration_id": "Iteration2910", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "3784bf150444c71e40d32ba0ed658a5a686426707d387535db1f1ccf4f65788e"} -->
The whole "word + level // k" family is REFUTED by the retained points: ref 76 flips at level 19 and the backpack refs at 20, but level//k changes at 19 only for k=19 (prime) and at 20 only for k in {2,4,5,10,20} - no k >= 2 flips at both (k=1 is absurd). The surviving shape is a DIRECT per-record level threshold (the record's own required level). Limits: the per-record level source is not identified; 30->20 composition unexplained. No port change. evidence/rl5-c639-level-division-family-refuted-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2911, "iteration_id": "Iteration2911", "cycle_id": "RE-C639", "started_utc": "2026-12-21T15:48:19.700394+00:00"} -->

<!-- re-report {"iteration": 2911, "iteration_id": "Iteration2911", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "b241bdfeeb7c12d1fc4fa789916a09b9b6da664a0b61f98734b4a7a459910066"} -->
Record-identity check: the 15:50 row (ref 76) is the same string '15:50:68:0:4294967295' (flags 0x44, saved -1) in EVERY retained capture across levels - the level-dependent exclusion is NOT encoded in the record's saved fields; the decision compares the hero level against a per-record value held elsewhere (id table, template level, or the comparison itself). Limits: threshold source not identified; 30->20 composition unexplained. No port change. evidence/rl5-c639-record-identity-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2912, "iteration_id": "Iteration2912", "cycle_id": "RE-C639", "started_utc": "2026-12-21T15:49:21.397781+00:00"} -->

<!-- re-report {"iteration": 2912, "iteration_id": "Iteration2912", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "37978051ac7a851372911ace33b7e532a62faf4de102c50f1455d3fbeb58d4b0"} -->
Correction of my own 2907 control: grouping the retained hit logs by sheet object gives exactly ONE object per log with count 20 THROUGHOUT in both runs/re-2821 (the C622 L20 capture) and runs/re-2886 (L4) - so "count 20 matches the staged L4 save" was NOT a valid same-hit control, and the recorded "count 30 at L20" is not reproduced by the retained re-2821 log. The 30->20 composition question rests on the C622 evidence text, not on the retained log - resolve that discrepancy before any composition claim. Limits: does not say which log/save the count-30 came from. No port change. evidence/rl5-c639-count-control-corrected-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2913, "iteration_id": "Iteration2913", "cycle_id": "RE-C639", "started_utc": "2026-12-21T15:50:40.681684+00:00"} -->

<!-- re-report {"iteration": 2913, "iteration_id": "Iteration2913", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "d5ba9089cdd68917307f47a199c863b6e66771a7cd8d16948e69d25f7bce1905"} -->
Count audit over EVERY retained hit log: 205109 PUMP records, the count field is ALWAYS 20 - no retained log shows 30, including the L20 capture re-2821. The "30 at L20" figure in the C622 evidence has no support in any retained artifact, so the 30->20 composition question is not reproducible from the tree and stays unverified until a retained log shows it. Limits: does not prove the L20 log never had 30 (that log may not be retained). No port change. evidence/rl5-c639-count-audit-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2914, "iteration_id": "Iteration2914", "cycle_id": "RE-C639", "started_utc": "2026-12-21T15:56:21.600650+00:00"} -->

<!-- re-report {"iteration": 2914, "iteration_id": "Iteration2914", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "11f837a5b61fc56bb3b4ce79288f5359826dad7b0700279a5352011e930d4140"} -->
Appender characterized (runs/re-2904-ghidra.log): FUN_14050dd0 is a COPY/MERGE - source object iVar12 (needs flags bit 2 at +0x14), records at iVar12+0x110c with count +0x14f4 (stride 0x14), SKIPS records with flag 0x20 (line 92), and writes each kept record into a free destination slot (bitmap param_1+0xc, grow FUN_14058654, base param_1+4). NO level comparison in the appender - the level gate must live in the SOURCE-list builder (iVar12+0x110c/+0x14f4). Limits: the source object's identity is not proven. No port change. evidence/rl5-c639-appender-characterized-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2915, "iteration_id": "Iteration2915", "cycle_id": "RE-C639", "started_utc": "2026-12-21T15:57:32.923988+00:00"} -->

<!-- re-report {"iteration": 2915, "iteration_id": "Iteration2915", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "8e051b7d712e5316b40a9472760dea5f6afa8006972da47bab0a12bded926790"} -->
Source object identified: in FUN_14050dd0(this, param_1, ...) the CONTAINER is param_1 and this only supplies a registry index - this+0x14 is validated against DAT_14088dc4 (count +0x256c, bitmap +0x2568, table +0x2564) and iVar12 = table[index] is the source. So the appender merges one registry object's modifier list (+0x110c, count +0x14f4, flags +0x14 bit 2) into the sheet container; the level filter lives in that object's list builder. Next: census writers of source+0x14f4. Limits: the object's type is inferred from the registry's known role; no port change. evidence/rl5-c639-source-object-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2916, "iteration_id": "Iteration2916", "cycle_id": "RE-C639", "started_utc": "2026-12-21T15:58:39.135585+00:00"} -->

<!-- re-report {"iteration": 2916, "iteration_id": "Iteration2916", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "9e6561e0387cde6af7c3b49bcdc7efdfbcf5e74c56173d19cbc0f3c63330b583"} -->
Writers of source+0x14f4: 22 references, stores in 7 functions (FUN_14018848 x2, FUN_1404f980, FUN_1401d8bc, FUN_14018f7c, FUN_1401798c, FUN_1401792c, FUN_1401757c). FUN_1401792c (body [1401792c, 14017988]) is a plain bounded appender - increments when count < 0x32 and count < capacity (+0x14f8), copies five dwords at stride 0x14 into +0x110c - with NO requirement/level comparison, so the filter is in ITS CALLER. Next: CallersOf FUN_1401792c. Limits: no comparison bound yet. No port change. evidence/rl5-c639-count-writers-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2917, "iteration_id": "Iteration2917", "cycle_id": "RE-C639", "started_utc": "2026-12-21T16:00:11.085634+00:00"} -->

<!-- re-report {"iteration": 2917, "iteration_id": "Iteration2917", "cycle_id": "RE-C639", "outcome": "partial", "body_sha256": "ffa9541b92bf890191ac5deba5137234317f6e0e03f2ae5a8beb0a0f0d67e166"} -->
Filter chain located: FUN_1401792c's main caller FUN_140549a0 (body [140549a0, 14054ee0], 7 sites) iterates a table at param_1+0x4cc4 (count +0x4cc8, stride 0x18), resolves each entry with FUN_1404f980 and appends to the modifier list ONLY when its return is 0. So the accept/reject gate is FUN_1404f980 (the IDSPEC resolver), not the appender. Next: the FUN_1404f980 arm comparing requirement/level against the hero. Limits: the specific arm is not isolated. No port change. evidence/rl5-c639-filter-chain-20261221.json.
<!-- /re-report -->
