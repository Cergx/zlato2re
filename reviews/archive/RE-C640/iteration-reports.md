<!-- re-reports {"cycle_id":"RE-C640","revision":2,"review_baseline":2923,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2918, "iteration_id": "Iteration2918", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:07:33.671883+00:00"} -->

<!-- re-report {"iteration": 2918, "iteration_id": "Iteration2918", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "5300061f7aa2532a9db66ec58317f65b4e7a50e27efb7c8a30130199acf55bf1"} -->
FUN_1404f980 skeleton (body [1404f980, 1405063f]): the first switch is on the IDSPEC id (param_3) - 0/1/2 and 0x24-0x29 to the common D_0 path; 0x1f clamps via +0x14fc; 0x47 CLEARS the modifier count (param_2+0x14f4 = 0) and calls FUN_1400e020; 0x48 sets DAT_1407fb70+0x8c = 1; 0x4a-0x4d are summons. After the switch a param_3[2]&0x80 early-out leads to a SECOND switch on local_c4 - the next target for the requirement/level arm. Limits: no requirement/level arm bound yet. No port change. evidence/rl5-c640-idspec-skeleton-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2919, "iteration_id": "Iteration2919", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:09:12.193749+00:00"} -->

<!-- re-report {"iteration": 2919, "iteration_id": "Iteration2919", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "17fcdfcb9e31c3ee3a5da91fa4c5ca5f4cd9f9c3a495e41dd885f4487e4f1447"} -->
Second-switch leg, bounded negative: local_c4 = *param_3 (the same IDSPEC id), and the stat-reading comparisons (id 0x27 with FUN_1400cb64 slot 3 > 0xe, id 0x26 with slot 2 > 0xe, gated by DAT_1407fc64+0x8c) are DAMAGE-scaling adjustments, not requirement checks. The requirement/level arm remains unisolated. Next: the caseD_0 path (local_bc & 0x400 branch, another switch on local_c4) and the record-generation callers. Limits: no requirement arm bound. No port change. evidence/rl5-c640-second-switch-negative-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2920, "iteration_id": "Iteration2920", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:10:18.246390+00:00"} -->

<!-- re-report {"iteration": 2920, "iteration_id": "Iteration2920", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "ecba3dd67b7f79492a6f5374f7b2cf2a4d1c417f4303b089a93811b82c13a57e"} -->
caseD_0 path read: FUN_1404f980 also GENERATES modifier records - local_c4 == 0 appends id 0x50 via FUN_1401792c(param_2, ...), local_c4 == 1 appends 0x50 with amount 0x1b - so the resolver both decides the entry's own append (caller appends on return 0) and adds derived status records. No requirement/level comparison in these arms; the remaining unread region is the top guards (local_bc bits 2/4 reading a DAT_14088e14 vtable+0xc getter vs two float constants). Limits: no requirement arm bound. No port change. evidence/rl5-c640-record-generation-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2921, "iteration_id": "Iteration2921", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:11:26.019058+00:00"} -->

<!-- re-report {"iteration": 2921, "iteration_id": "Iteration2921", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "410a94a8a4627d2da51696a19230ecaed3cb8faf58e448791182726d9054abb5"} -->
Top guards read: the IDSPEC entry is param_3 = (id, value, flags, x, y); flags bits 2 and 4 gate on a getter at (*DAT_14088e14)+0xc compared with float constants (return 0 on mismatch) - a CLOCK/PHASE gate inside the spec, not a level gate. DAT_14088e14 is the interface also used as this_00 in the arms. Next: the level/requirement gate is still not found in FUN_1404f980 - consider that the sheet-effect gate may not live in this resolver at all. Limits: the getter's clock semantics are inferred from C622/C623, not re-proven. No port change. evidence/rl5-c640-top-guards-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2922, "iteration_id": "Iteration2922", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:12:26.192257+00:00"} -->

<!-- re-report {"iteration": 2922, "iteration_id": "Iteration2922", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "a62d97df58108fcdb038cb6997496737d90427ede54c449e09a506cbeb022d00"} -->
Predicate body read (runs/re-2874-ghidra.log): FUN_1400dec0 compares packed nibbles of a record dword (>>8 & 0xf, & 0xf, >>0x18 & 0xf, >>0x10 & 0xf) against an hour value and this+0x30 (minute) - a per-record TIME-WINDOW check, not a level/requirement gate. So the modifier manager filters by time only; the level-dependent worn-effect exclusion must live in the sheet's stat summation. Next: that summation. Limits: hour/minute reading follows the C622/C633 bindings; packing inferred from nibble widths. No port change. evidence/rl5-c640-predicate-time-window-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2923, "iteration_id": "Iteration2923", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:13:30.444783+00:00"} -->

<!-- re-report {"iteration": 2923, "iteration_id": "Iteration2923", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "a7b19c81e2bcb30ae383567edc7c42f9dd990ff84e38f6ffa5e9d89307d2b15c"} -->
Sheet-summation census (bounded): 85 functions in Server.dll reference all three container fields (+0x44, +0x48, +0x4c), so the triple reference alone does not identify the sheet stat summation - the next filter is a stride-0x14 record loop adding amounts into a stat array. No function was decompiled in this step. Limits: summation not identified; no port change. evidence/rl5-c640-summation-census-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2924, "iteration_id": "Iteration2924", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:25:29.898713+00:00"} -->

<!-- re-report {"iteration": 2924, "iteration_id": "Iteration2924", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "0257d077e8e36a8f2dcc24cef00701048a6d289162129d6be4aa22efc047e9e4"} -->
Post-filter attempt (bounded): the retained 0x48 census log carries no store/read markers, so the 85 triple-reference functions cannot be split offline into writers and readers (128 reference 0x48 in total). Per the appender-split skill the next target is the BUILDER of the worn source list (item-side code creating a worn row from template data), with the template-level requirement hypothesis as the lead. Limits: no Ghidra query this step; no port change. evidence/rl5-c640-writer-split-attempt-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2925, "iteration_id": "Iteration2925", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:26:08.751498+00:00"} -->

<!-- re-report {"iteration": 2925, "iteration_id": "Iteration2925", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "f35494264ced22e2bc3d652621d338779362d421767dd0b808ab0cc162e287b6"} -->
CORRECTION of 2922: FUN_1400dec0 is the LEVEL-RANGE gate, not a time window - the port already decodes it (replay/modifier_eval.py row_applicable, docstring names FUN_1400dec0: flags bit 0x08, min/max level and sublevel from the packed nibbles; same in hero_effective.py). uVar3 is the hero level, this+0x30 the sublevel. Consequence: the level gate exists for modifier rows but worn template rows are summed as flags 0x40 without it (hero_card._template_rows drops flags). Next: check worn rows for flag 0x08 and route them through row_applicable, pinned by test_hero_card and a save-corpus case. Limits: no new Ghidra query; no port change yet. evidence/rl5-c640-predicate-is-level-range-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2926, "iteration_id": "Iteration2926", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:26:56.972133+00:00"} -->

<!-- re-report {"iteration": 2926, "iteration_id": "Iteration2926", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "8820ba20bdf80e9dac33f0a38abfa573161ec84b350aa2eb30d2be64d2fba510"} -->
Template-level-range hypothesis REFUTED for worn accessories: all 9 gated accessory templates (5,16,35,76,89,213,216,225,239) have flags with ZERO level nibbles (flags 0x41/0x42/0x44/0x81/0x84 = subtype in the low bits plus 0x80). So worn template rows never trigger the level-range gate of FUN_1400dec0 via their flags word - the level-dependent worn-effect rule is not a template flag. Next: the saved worn row fields or the requirement words props[11..17]. Limits: only the 9 known gated uids scanned; no port change. evidence/rl5-c640-template-range-refuted-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2927, "iteration_id": "Iteration2927", "cycle_id": "RE-C640", "started_utc": "2026-12-21T16:28:09.937458+00:00"} -->

<!-- re-report {"iteration": 2927, "iteration_id": "Iteration2927", "cycle_id": "RE-C640", "outcome": "partial", "body_sha256": "e1856e7fc513167d95be6a9ec15ad9f84983267486090a08fd45e172dc33db34"} -->
Consolidation: the port's worn model structurally drops the fields the level gate needs. load_hero_worn_mods yields (kind, reference, ((effect, amount), ...)) - flags and packed of the 0x14-byte native records are discarded at _load_hero_group_mods - and template rows are (effect, amount, flags, zero) with the fourth word asserted 0. So the native level-range gate (flags 0x08 + packed nibbles, FUN_1400dec0) is not missing from a formula: it is unrepresentable in the worn data model. The fix leg (next cycle): retain flags/packed, route worn records through row_applicable, pin with test_hero_card and a save-corpus case. Limits: the native gate on saved worn records is inferred, not observed in a trace; no port change. evidence/rl5-c640-worn-model-drops-gate-fields-20261221.json.
<!-- /re-report -->
