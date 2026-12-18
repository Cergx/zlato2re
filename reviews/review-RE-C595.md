# RE-C595 r2/G6 · 2026-12-18 · close_partial

**Partial at the hard maximum.** Ten starts, 2685–2694, ten completed
card reports, none failed, interrupted or open. Baseline 2684, r2 review
baseline 2689, two intervals of five. The verified boundary is a worn-item
lookup and a recorded manifest change, not the promised path to the drawn
hero. No new gameplay, native capture, admitted comparison or PORT_ONLY
Viewer integration. `replay/input_play.py:compose_movement_view` still uses
the given sprite or `presentation.frame()`, plus participant bodies and
PORT_ONLY markers. It does not consume this manifest. No save-switch,
cache-invalidation or final-frame acceptance. Do not extend or relabel C595.

## Findings and corrections to the archived reports

Read [the interval review](review-RE-C595-r1.md) with the verbatim reports.
2685–2689 separated the HAD trailer from the SEQ writer, left the profile
provider open, found a real +1 staff overrun, compared sentinel transparency
in 78 affected records and measured varying margins on one profile. No SEQ
reader, clipping rule or native foot registration followed. The N09 directory
negative has now been explicitly withdrawn in `wear-profile-slot-20261218.json`.

I compared the five r2 evidence files under `evidence/` with the reports,
implementation and available assertions. This is a source review, not a
re-execution of the censuses or tests. Apply these qualifications in STATE,
evidence and reporting; keep the original reports intact.

- **2690 N10 · `wear-resource-contract-20261218.json`.** `worn_table` in
  `tools/wear_appearance_report.py` supplies group 2; `replay/wear_resource.py`
  itself accepts a UID, not proof it is worn. Label → tech → group/slot →
  case-normalized profile/kind directories, or `unknown_item`, `unknown_group`,
  `no_resource`. Slot1 records: four mapped, six `unknown_group` in the
  evidence. `tests/test_wear_resource_contract.py` checks directory presence
  for 131/131 groups, UID 702 and named negatives. It does **not** pin every
  disposition, every placement, the 17-member count or standing-file
  availability. Directory coverage overturns 0/88, not the missing selector.
- **2691 N02 · `wear-seq-values-20261218.json`.** Correct `value_zero`:
  the breakdown reports **1660 zeros**, not 1674 (1660 + 14 ones). The five
  shield bins sum to 5148. Armor is all 2; eight files are all zero, all
  shield. The 5880 zero-valued IAD joins are a different population. Sentinels
  only at 2 and 4 (76 and 588); both also occur without sentinels. This rules
  out a simple equivalence, not every predictive relation. Non-sentinel is
  not a pixel measurement and stored pixels do not rule out hiding at draw
  time. `tests/test_wear_seq_values.py` compares each available matrix to
  its key's first matrix, **including itself** (227 same / 118 different),
  not seven distinct profiles per key or all pairs. The report aggregates
  kinds, not a full file-by-action listing. No byte semantics or tie order.
- **2692 N11 · `wear-profile-boundaries-20261218.json`.** Two candidate
  profiles, not three: CBW and STG (`Rujie_bronza`) → xbows_guns; BOW →
  bows. Drop the unsupported “staff” gloss and “selects” at runtime. The two
  ammo techs reportedly refuse. Distinct a52e and 52ab slot1 sources reportedly
  agree on ten worn keys, not on all save data. The test checks slot and
  directory mappings separately, not the 32-save census, both identities or
  ammo. A third boundary needs a readable save wearing a mapped weapon outside
  those two profiles.
- **2693 N16a · `wear-manifest-delta-20261218.json`.** Moving UID 265 to
  the bag reportedly removes only Diadem_goluboy from the resolved-group
  manifest. Two unchanged rebuilds agree. **LIFE set to itself is another
  no-change control**, not an unrelated state change (`NativeSave.life` writes
  the supplied integer). One removal is not a universal one-item rule. Slot1
  vs slot4 varies other gear; it is not an isolated profile switch. Require
  a verified different unrelated value and a controlled same-owner weapon
  swap before claiming those invariances. No pixel result.
- **2694 N13 · `wear-row-mirror-20261218.json`.** Reported zero exact
  other-row matches over 1335 rows of available IAD tables for four groups
  across the corpus, both transforms, reported minimum L1 28. Not four
  groups in every profile (Arbalet_platina is xbows_guns only). No retained
  known-mirror positive or per-row listing in this evidence. Treat as a
  limited bbox comparison, **not proof of independent drawings**, directions,
  or absence of reuse/reflection at submission. Require a known reflected
  control and the actual row consumer before promotion.

## Decision

Select **RE-C596 r1/G6** for an independent question: which descriptor fields
actually determine frame geometry, timing and overlap-sensitive decisions?
Use the [night queue](../docs/NIGHT_QUEUE_2026-12-18.md) N07 → N14 →
N03/N04 data controls. Do not spend starts repeating the save census or
converting unknown order into a renderer. N12/N15 conditional, N16b after
N15, N17 blocked; N18–N21 reserve. Preserve the single 04:58:01–13:58:01 UTC
window, offline only, zero sessions/launches. N=5 from 2694, max ten.

The case mismatch cost a correction; retain both normalized positive anchors.
No reason to repeat the earlier store failures, split a mechanism across
queries or run an optimization cycle: no measured renderer cost or speedup.
Retain discriminating rows with future counts. No operator assistance needed.
Default: align the sole NEXT and correct live overclaims, verify/activate this
transition and obtain one acknowledged C595 result before successor work.
